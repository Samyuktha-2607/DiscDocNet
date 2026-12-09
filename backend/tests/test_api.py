"""Comprehensive API, validation, and database tests for DiscDockNet backend."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from database import Base, get_db  # noqa: E402
import models  # noqa: F401, E402
from main import app  # noqa: E402
from services import import_service  # noqa: E402
from services.seed_data import seed_reference_data  # noqa: E402


@pytest.fixture(autouse=True)
def clean_db(tmp_path, monkeypatch):
    monkeypatch.setattr(import_service, "UPLOADS_DIR", tmp_path / "uploads")
    test_db_path = tmp_path / "test_discdocknet.db"
    test_engine = create_engine(
        f"sqlite:///{test_db_path}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    try:
        seed_reference_data(db)
    finally:
        db.close()

    def override_get_db():
        s = TestingSessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    test_engine.dispose()


client = TestClient(app)


def test_health_and_dashboard_initial_pending_states():
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    dash = client.get("/api/dashboard")
    assert dash.status_code == 200
    data = dash.json()
    assert data["compounds_count"] == 5
    assert data["proteins_count"] == 14
    assert data["docking_records_count"] == 0
    assert data["ppi_edges_count"] == 0
    assert data["hub_genes_count"] == 0
    assert data["go_terms_count"] == 0
    assert data["kegg_pathways_count"] == 0
    assert data["docking_performed"] is False


def test_compounds_and_svg_generation():
    res = client.get("/api/compounds")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 5
    names = {c["name"] for c in items}
    assert names == {"Curcumin", "Quercetin", "Resveratrol", "Melatonin", "Baicalein"}
    for c in items:
        assert c["structure_svg"] is not None
        assert "<svg" in c["structure_svg"]

    search = client.get("/api/compounds/search?q=Curcumin")
    assert search.status_code == 200
    assert len(search.json()) == 1
    assert search.json()[0]["pubchem_cid"] == "969516"

    missing = client.get("/api/compounds/9999")
    assert missing.status_code == 404


def test_proteins_list_and_search():
    res = client.get("/api/proteins")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 14
    genes = {p["gene_symbol"] for p in items}
    assert {"ADAMTS5", "MMP7", "MMP13", "TNF", "IL6", "IL1B", "IKBKB", "NLRP3", "HIF1A", "SIRT1", "SOX9", "STAT3", "COL2A1", "ACAN"} == genes

    pdb_search = client.get("/api/proteins/search?q=2AZ5")
    assert pdb_search.status_code == 200
    assert pdb_search.json()[0]["gene_symbol"] == "TNF"


def test_pending_states_before_upload():
    docking = client.get("/api/docking").json()
    assert docking["docking_performed"] is False
    assert "Docking analysis pending" in docking["status_message"]

    ppi = client.get("/api/ppi").json()
    assert ppi["has_data"] is False

    hubs = client.get("/api/hub-genes").json()
    assert hubs["has_data"] is False

    go = client.get("/api/go").json()
    assert go["has_data"] is False

    kegg = client.get("/api/kegg").json()
    assert kegg["has_data"] is False
    assert len(kegg["reference_categories"]) == 5


def test_docking_csv_upload_valid_and_invalid():
    # Invalid extension
    bad_ext = client.post(
        "/api/docking/upload",
        files={"file": ("bad.exe", b"abc", "application/octet-stream")},
    )
    assert bad_ext.status_code == 400

    # Missing required column
    missing_col = client.post(
        "/api/docking/upload",
        files={"file": ("missing.csv", b"compound,target\nCurcumin,TNF\n", "text/csv")},
    )
    assert missing_col.status_code == 400
    assert "Missing required column" in missing_col.json()["detail"]

    # Non-numeric binding energy
    bad_num = client.post(
        "/api/docking/upload",
        files={
            "file": (
                "badnum.csv",
                b"compound_name,target_gene,binding_energy\nCurcumin,TNF,not_a_number\n",
                "text/csv",
            )
        },
    )
    assert bad_num.status_code == 400
    assert "invalid numeric value" in bad_num.json()["detail"]

    # Valid TSV upload
    valid_tsv = (
        "compound_name\ttarget_gene\tbinding_energy\trmsd\thydrogen_bonds\tdocking_software\n"
        "Curcumin\tTNF\t-7.85\t1.12\tLYS98, TYR119\tAutoDock 4.2.6\n"
        "Quercetin\tMMP13\t-8.10\t0.95\tALA186, LEU185\tAutoDock 4.2.6\n"
    )
    ok = client.post(
        "/api/docking/upload",
        data={"source": "AutoDock 4.2.6 Lab Run", "replace_mode": "replace"},
        files={"file": ("test_docking.tsv", valid_tsv.encode("utf-8"), "text/tab-separated-values")},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["imported_rows"] == 2
    assert os.path.exists(body["upload"]["stored_path"])

    filtered = client.get("/api/docking?compound=Curcumin").json()
    assert filtered["docking_performed"] is True
    assert filtered["total_records"] == 1
    assert filtered["results"][0]["target_gene"] == "TNF"


def test_ppi_hub_go_kegg_and_exports():
    # PPI JSON upload
    ppi_json = '{"edges":[{"protein_a":"TNF","protein_b":"IL6","combined_score":0.99},{"protein_a":"IL6","protein_b":"STAT3","combined_score":0.97}]}'
    r_ppi = client.post(
        "/api/ppi/upload",
        data={"source": "STRING v12"},
        files={"file": ("string_ppi.json", ppi_json.encode("utf-8"), "application/json")},
    )
    assert r_ppi.status_code == 200
    ppi_out = client.get("/api/ppi").json()
    assert ppi_out["has_data"] is True
    assert ppi_out["node_count"] == 3
    assert ppi_out["edge_count"] == 2

    # Hub genes CSV upload
    hub_csv = "gene_symbol,ranking,centrality_score,algorithm,degree\nTNF,1,120.5,MCC,12\nIL6,2,110.2,MCC,11\n"
    r_hub = client.post(
        "/api/hub-genes/upload",
        files={"file": ("cytohubba.csv", hub_csv.encode("utf-8"), "text/csv")},
    )
    assert r_hub.status_code == 200
    assert client.get("/api/hub-genes").json()["total_records"] == 2

    # GO invalid category then valid CSV
    bad_go = "category,term_id,term_name,gene_count,p_value\nINVALID,GO:0001,Test,3,0.01\n"
    assert (
        client.post("/api/go/upload", files={"file": ("go.csv", bad_go.encode("utf-8"), "text/csv")}).status_code
        == 400
    )

    good_go = "category,term_id,term_name,gene_count,p_value,fdr\nBP,GO:0006954,inflammatory response,6,0.0001,0.001\n"
    assert (
        client.post("/api/go/upload", files={"file": ("go.csv", good_go.encode("utf-8"), "text/csv")}).status_code
        == 200
    )
    assert client.get("/api/go?category=BP").json()["total_records"] == 1

    # KEGG CSV
    kegg_csv = "pathway_id,pathway_name,gene_count,p_value,fdr\nhsa04668,TNF signaling pathway,5,0.0002,0.002\n"
    assert (
        client.post("/api/kegg/upload", files={"file": ("kegg.csv", kegg_csv.encode("utf-8"), "text/csv")}).status_code
        == 200
    )
    kegg_out = client.get("/api/kegg").json()
    assert kegg_out["has_data"] is True
    assert kegg_out["significant_count"] == 1

    # Global search
    sr = client.get("/api/search?q=TNF").json()
    assert len(sr["proteins"]) >= 1
    assert len(sr["hub_genes"]) == 1
    assert len(sr["kegg_results"]) == 1

    # CSV and PDF reports
    csv_resp = client.get("/api/reports/csv/proteins")
    assert csv_resp.status_code == 200
    assert "ADAMTS5" in csv_resp.text

    pdf_resp = client.get("/api/reports/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF-")

    # Clear PPI back to pending
    clr = client.delete("/api/datasets/ppi")
    assert clr.status_code == 200
    assert client.get("/api/ppi").json()["has_data"] is False


def test_compound_targets_gene_disease_and_empty_file_validation():
    # Empty file rejected
    empty_resp = client.post(
        "/api/datasets/upload/docking",
        files={"file": ("empty.csv", b"", "text/csv")},
    )
    assert empty_resp.status_code == 400

    # Compound-target CSV import
    ct_csv = "compound_name,gene_symbol,interaction_type,confidence_score,evidence_source\nCurcumin,IKBKB,Inhibitor candidate,0.82,STITCH\n"
    r_ct = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "STITCH", "replace_mode": "replace"},
        files={"file": ("ct.csv", ct_csv.encode("utf-8"), "text/csv")},
    )
    assert r_ct.status_code == 200
    comps = client.get("/api/compounds/search?q=Curcumin").json()
    assert len(comps[0]["associated_targets"]) == 1
    assert comps[0]["associated_targets"][0]["gene_symbol"] == "IKBKB"

    # Open Targets / DisGeNET TSV import
    gd_tsv = "target.approvedSymbol\ttargetId\tglobalScore\tdatasourceId\nMMP13\tENSG00000137745\t0.74\tOpenTargets\n"
    r_gd = client.post(
        "/api/datasets/upload/gene_disease",
        data={"source": "Open Targets", "replace_mode": "append"},
        files={"file": ("ot_ivdd.tsv", gd_tsv.encode("utf-8"), "text/tab-separated-values")},
    )
    assert r_gd.status_code == 200
    mmp13 = client.get("/api/proteins/search?q=MMP13").json()[0]
    assert mmp13["ensembl_id"] == "ENSG00000137745"
    assert mmp13["ivdd_association_score"] == pytest.approx(0.74)
    assert mmp13["evidence_source"] == "OpenTargets"
