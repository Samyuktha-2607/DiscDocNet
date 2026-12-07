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

    # Legacy 5-column Compound-target CSV import remains backward-compatible
    ct_csv = "compound_name,gene_symbol,interaction_type,confidence_score,evidence_source\nCurcumin,IKBKB,Inhibitor candidate,0.82,STITCH\n"
    r_ct = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "STITCH", "replace_mode": "replace"},
        files={"file": ("ct.csv", ct_csv.encode("utf-8"), "text/csv")},
    )
    assert r_ct.status_code == 200
    comps = client.get("/api/compounds/search?q=Curcumin").json()
    assert len(comps[0]["associated_targets"]) == 1
    legacy_row = comps[0]["associated_targets"][0]
    assert legacy_row["gene_symbol"] == "IKBKB"
    assert legacy_row["confidence_score"] == pytest.approx(0.82)
    assert legacy_row["activity_type"] is None
    assert legacy_row["activity_value"] is None
    assert legacy_row["activity_units"] is None
    assert legacy_row["assay_id"] is None
    assert legacy_row["pmid"] is None
    assert legacy_row["source_record_id"] is None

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


def test_compound_target_migration_preserves_existing_rows_and_is_idempotent(tmp_path):
    from sqlalchemy import inspect as sa_inspect, text
    from init_db import ensure_schema_migrations

    legacy_db = tmp_path / "legacy.db"
    eng = create_engine(f"sqlite:///{legacy_db}", connect_args={"check_same_thread": False})
    try:
        with eng.begin() as conn:
            conn.execute(
                text(
                    """
                    CREATE TABLE compound_targets (
                        id INTEGER PRIMARY KEY,
                        compound_id INTEGER,
                        protein_id INTEGER,
                        compound_name VARCHAR(128) NOT NULL,
                        gene_symbol VARCHAR(64) NOT NULL,
                        interaction_type VARCHAR(128),
                        confidence_score FLOAT,
                        evidence_source VARCHAR(255) NOT NULL,
                        dataset_upload_id INTEGER
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO compound_targets
                    (id, compound_id, protein_id, compound_name, gene_symbol, interaction_type, confidence_score, evidence_source, dataset_upload_id)
                    VALUES (1, 1, 3, 'Curcumin', 'MMP13', 'Curated', 0.91, 'STITCH', NULL)
                    """
                )
            )

        first = ensure_schema_migrations(eng)
        assert set(first["added_columns"]) == {
            "activity_type",
            "activity_value",
            "activity_units",
            "assay_id",
            "pmid",
            "source_record_id",
        }
        assert len(first["created_indexes"]) == 4

        second = ensure_schema_migrations(eng)
        assert second["added_columns"] == []
        assert second["created_indexes"] == []

        cols = {c["name"] for c in sa_inspect(eng).get_columns("compound_targets")}
        assert {
            "activity_type",
            "activity_value",
            "activity_units",
            "assay_id",
            "pmid",
            "source_record_id",
        }.issubset(cols)

        with eng.connect() as conn:
            row = conn.execute(
                text(
                    "SELECT compound_name, gene_symbol, confidence_score, activity_type, activity_value, activity_units, assay_id, pmid, source_record_id FROM compound_targets WHERE id = 1"
                )
            ).fetchone()
            assert row == ("Curcumin", "MMP13", pytest.approx(0.91), None, None, None, None, None, None)
    finally:
        eng.dispose()


def test_compound_target_experimental_activity_validation_and_units():
    # Valid CSV testing IC50/Ki/Kd/EC50 preservation, micro-unit variants (uM, µM, μM), NULLs, and confidence separation
    valid_csv = (
        "compound_name,gene_symbol,interaction_type,confidence_score,activity_type,activity_value,activity_units,assay_id,pmid,source_record_id,evidence_source\n"
        "Curcumin,MMP13,Inhibitor,0.95,IC50,1.25,\u00b5M,CHEMBL_ASSAY_1,PMID:12345678,ACT_001,ChEMBL\n"
        "Quercetin,IKBKB,Inhibitor,,ki,320,nM,CHEMBL_ASSAY_2,23456789,ACT_002,BindingDB\n"
        "Resveratrol,SIRT1,Activator,0.88,EC50,2.5,\u03bcM,CHEMBL_ASSAY_3,,ACT_003,ChEMBL\n"
        "Melatonin,TNF,Direct Binding,,Kd,0.4,uM,BIND_ASSAY_4,34567890,ACT_004,BindingDB\n"
        "Baicalein,IL1B,Predicted Link,0.77,,,,,,,STITCH\n"
    )
    ok = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "Mixed Curated", "replace_mode": "replace"},
        files={"file": ("exp_ct.csv", valid_csv.encode("utf-8"), "text/csv")},
    )
    assert ok.status_code == 200
    assert ok.json()["imported_rows"] == 5

    cur = client.get("/api/compounds/search?q=Curcumin").json()[0]["associated_targets"][0]
    assert cur["activity_type"] == "IC50"
    assert cur["activity_value"] == pytest.approx(1.25)
    assert cur["activity_units"] == "uM"
    assert cur["confidence_score"] == pytest.approx(0.95)
    assert cur["assay_id"] == "CHEMBL_ASSAY_1"
    assert cur["pmid"] == "12345678"
    assert cur["source_record_id"] == "ACT_001"
    assert cur["evidence_source"] == "ChEMBL"

    que = client.get("/api/compounds/search?q=Quercetin").json()[0]["associated_targets"][0]
    assert que["activity_type"] == "Ki"
    assert que["activity_units"] == "nM"
    assert que["confidence_score"] is None

    resv = client.get("/api/compounds/search?q=Resveratrol").json()[0]["associated_targets"][0]
    assert resv["activity_type"] == "EC50"
    assert resv["activity_units"] == "uM"

    mel = client.get("/api/compounds/search?q=Melatonin").json()[0]["associated_targets"][0]
    assert mel["activity_type"] == "Kd"
    assert mel["activity_units"] == "uM"

    bai = client.get("/api/compounds/search?q=Baicalein").json()[0]["associated_targets"][0]
    assert bai["confidence_score"] == pytest.approx(0.77)
    assert bai["activity_type"] is None
    assert bai["activity_value"] is None
    assert bai["activity_units"] is None

    # Windows-1252 encoded µM should also decode and normalize cleanly
    cp1252_csv = (
        "compound_name,gene_symbol,activity_type,activity_value,activity_units\n"
        "Curcumin,TNF,IC50,3.5,\u00b5M\n"
    ).encode("cp1252")
    ok_cp = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "ChEMBL", "replace_mode": "append"},
        files={"file": ("cp1252.csv", cp1252_csv, "text/csv")},
    )
    assert ok_cp.status_code == 200

    # Reject missing activity_type when activity_value is supplied
    missing_type = "compound_name,gene_symbol,activity_value,activity_units\nCurcumin,MMP13,1.5,uM\n"
    r1 = client.post(
        "/api/datasets/upload/compound_targets",
        files={"file": ("no_type.csv", missing_type.encode("utf-8"), "text/csv")},
    )
    assert r1.status_code == 400
    assert "activity_type" in r1.json()["detail"]

    # Reject missing activity_units for concentration-based endpoint
    missing_units = "compound_name,gene_symbol,activity_type,activity_value\nCurcumin,MMP13,IC50,1.5\n"
    r2 = client.post(
        "/api/datasets/upload/compound_targets",
        files={"file": ("no_units.csv", missing_units.encode("utf-8"), "text/csv")},
    )
    assert r2.status_code == 400
    assert "activity_units" in r2.json()["detail"]

    # Reject censored measurements like >10000 or <0.5 without silently stripping qualifiers
    for bad_val in (">10000", "<0.5", "~2.0"):
        censored = f"compound_name,gene_symbol,activity_type,activity_value,activity_units\nCurcumin,MMP13,IC50,{bad_val},nM\n"
        r3 = client.post(
            "/api/datasets/upload/compound_targets",
            files={"file": ("censored.csv", censored.encode("utf-8"), "text/csv")},
        )
        assert r3.status_code == 400
        assert "censored" in r3.json()["detail"].lower()


def test_compound_target_scoped_replace_append_dedup_and_exports():
    import base64
    import csv
    import io
    import re
    import zlib

    # Seed initial records for two compounds: Curcumin and Quercetin
    initial_csv = (
        "compound_name,gene_symbol,interaction_type,confidence_score,evidence_source,activity_type,activity_value,activity_units,assay_id,pmid,source_record_id\n"
        "Curcumin,MMP13,Inhibitor,,ChEMBL,IC50,1.4,uM,ASSAY_1,11111111,REC_1\n"
        "Quercetin,IKBKB,Inhibitor,,BindingDB,Ki,320,nM,ASSAY_2,22222222,REC_2\n"
    )
    r0 = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "Mixed", "replace_mode": "replace"},
        files={"file": ("init.csv", initial_csv.encode("utf-8"), "text/csv")},
    )
    assert r0.status_code == 200
    assert r0.json()["imported_rows"] == 2

    # Scoped replace_uploaded for Curcumin must NOT delete Quercetin records
    cur_only_csv = (
        "compound_name,gene_symbol,interaction_type,confidence_score,evidence_source,activity_type,activity_value,activity_units,assay_id,pmid,source_record_id\n"
        "Curcumin,TNF,Inhibitor,,ChEMBL,IC50,2.1,uM,ASSAY_3,33333333,REC_3\n"
    )
    r_scoped = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "ChEMBL", "replace_mode": "replace_uploaded"},
        files={"file": ("cur_only.csv", cur_only_csv.encode("utf-8"), "text/csv")},
    )
    assert r_scoped.status_code == 200
    assert r_scoped.json()["imported_rows"] == 1
    assert any("preserved" in w.lower() for w in r_scoped.json()["warnings"])

    cur_targets = client.get("/api/compounds/search?q=Curcumin").json()[0]["associated_targets"]
    que_targets = client.get("/api/compounds/search?q=Quercetin").json()[0]["associated_targets"]
    assert len(cur_targets) == 1 and cur_targets[0]["gene_symbol"] == "TNF"
    assert len(que_targets) == 1 and que_targets[0]["gene_symbol"] == "IKBKB"

    # Scoped replace_uploaded is rejected for other dataset types
    bad_scope = client.post(
        "/api/datasets/upload/docking",
        data={"replace_mode": "replace_uploaded"},
        files={"file": ("dock.csv", b"compound_name,target_gene,binding_energy\nCurcumin,TNF,-7.5\n", "text/csv")},
    )
    assert bad_scope.status_code == 400

    # Safe append: skip exact duplicates (both DB and within-file), but preserve distinct endpoints & assays
    append_csv = (
        "compound_name,gene_symbol,interaction_type,confidence_score,evidence_source,activity_type,activity_value,activity_units,assay_id,pmid,source_record_id\n"
        "Curcumin,TNF,Inhibitor,,ChEMBL,IC50,2.1,uM,ASSAY_3,33333333,REC_3\n"
        "Curcumin,TNF,Inhibitor,,ChEMBL,Ki,0.85,uM,ASSAY_3B,33333333,REC_4\n"
        "Curcumin,TNF,Inhibitor,,ChEMBL,IC50,1.9,uM,ASSAY_4,44444444,REC_5\n"
        "Curcumin,TNF,Inhibitor,,ChEMBL,IC50,1.9,uM,ASSAY_4,44444444,REC_5\n"
        "Resveratrol,SIRT1,Predicted interaction,0.88,STITCH,,,,,,\n"
    )
    r_app = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "Curated", "replace_mode": "append"},
        files={"file": ("append.csv", append_csv.encode("utf-8"), "text/csv")},
    )
    assert r_app.status_code == 200
    assert r_app.json()["imported_rows"] == 3
    assert any("Skipped 2 exact duplicate" in w for w in r_app.json()["warnings"])

    cur_after = client.get("/api/compounds/search?q=Curcumin").json()[0]["associated_targets"]
    assert len(cur_after) == 3  # Original IC50 (ASSAY_3) + Ki (ASSAY_3B) + distinct IC50 (ASSAY_4)

    # CSV export includes all 11 columns and writes empty string for NULLs
    csv_resp = client.get("/api/reports/csv/compound_targets")
    assert csv_resp.status_code == 200
    assert 'discdocknet_compound_targets.csv' in csv_resp.headers.get("content-disposition", "")
    parsed_rows = list(csv.DictReader(io.StringIO(csv_resp.text)))
    assert len(parsed_rows) == 5
    assert list(parsed_rows[0].keys()) == [
        "compound_name",
        "gene_symbol",
        "interaction_type",
        "confidence_score",
        "evidence_source",
        "activity_type",
        "activity_value",
        "activity_units",
        "assay_id",
        "pmid",
        "source_record_id",
    ]
    resv_row = next(r for r in parsed_rows if r["compound_name"] == "Resveratrol")
    assert resv_row["confidence_score"] == "0.88"
    assert resv_row["activity_type"] == ""
    assert resv_row["activity_value"] == ""
    assert resv_row["pmid"] == ""

    # PDF export renders valid PDF containing actual compound-target summary metrics
    pdf_resp = client.get("/api/reports/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF-")
    extracted_chunks = []
    for m in re.finditer(rb"stream[\r\n]+(.*?)endstream", pdf_resp.content, flags=re.DOTALL):
        raw_stream = m.group(1).strip()
        try:
            if raw_stream.endswith(b"~>"):
                raw_stream = base64.a85decode(raw_stream[:-2].strip(), adobe=False)
            extracted_chunks.append(zlib.decompress(raw_stream).decode("latin-1", errors="ignore"))
        except Exception:
            pass
    pdf_text = "\n".join(extracted_chunks)
    assert "Compound-Target Associations" in pdf_text
    assert "4 with experimental activity" in pdf_text
    assert "ChEMBL" in pdf_text
    assert "BindingDB" in pdf_text
    assert "STITCH" in pdf_text
