"""Tests for Scientific Formula Explanation and Python Calculation features."""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from scipy.stats import hypergeom

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402

from database import Base, get_db  # noqa: E402
import models  # noqa: F401, E402
from main import app  # noqa: E402
from routes import assistant as assistant_route  # noqa: E402
from services import import_service  # noqa: E402
from services.formula_calculator import (  # noqa: E402
    R_KCAL_PER_MOL_K,
    STANDARD_TEMP_K,
    calculate_benjamini_hochberg,
    calculate_closeness_centrality,
    calculate_clustering_coefficient,
    calculate_degree_centrality,
    calculate_delta_g_from_ki,
    calculate_hypergeometric_ora,
    calculate_ki_from_delta_g,
    calculate_network_density,
    calculate_probability,
    calculate_summary_statistics,
    convert_concentration_units,
)
from services.llm_provider import GeminiLLMProvider  # noqa: E402
from services.seed_data import seed_reference_data  # noqa: E402


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(import_service, "UPLOADS_DIR", tmp_path / "uploads")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("DISCDOCKNET_LLM_PROVIDER", raising=False)

    test_db_path = tmp_path / "test_formulas.db"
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
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestingSessionLocal
    app.dependency_overrides.clear()
    test_engine.dispose()


client = TestClient(app)


def _seed_docking_and_ppi(db_session_factory):
    docking_csv = (
        "compound_name,target_gene,pdb_id,binding_energy,hydrogen_bond_count,status\n"
        "Quercetin,MMP13,2OW9,-9.12,4,completed\n"
        "Curcumin,MMP13,2OW9,-10.59,3,completed\n"
    )
    r_dock = client.post(
        "/api/docking/upload",
        data={"source": "Test AutoDock Batch", "replace_mode": "replace"},
        files={"file": ("dock.csv", docking_csv.encode("utf-8"), "text/csv")},
    )
    assert r_dock.status_code == 200

    db = db_session_factory()
    try:
        db.add_all(
            [
                models.ProteinInteraction(protein_a="TNF", protein_b="IL6", combined_score=0.99, interaction_source="STRING"),
                models.ProteinInteraction(protein_a="TNF", protein_b="IL1B", combined_score=0.98, interaction_source="STRING"),
                models.ProteinInteraction(protein_a="IL6", protein_b="IL1B", combined_score=0.97, interaction_source="STRING"),
            ]
        )
        db.commit()
    finally:
        db.close()


def test_ki_and_delta_g_calculations_and_units():
    ki_res = calculate_ki_from_delta_g(-10.59)
    assert ki_res.status == "ok"
    expected_m = math.exp(-10.59 / (R_KCAL_PER_MOL_K * STANDARD_TEMP_K))
    assert ki_res.structured_values["ki_M"] == pytest.approx(expected_m, rel=1e-9)
    assert ki_res.structured_values["ki_nM"] == pytest.approx(expected_m * 1e9, rel=1e-9)
    assert "nM" in ki_res.unit_conversions
    assert "µM" in ki_res.unit_conversions
    assert "mM" in ki_res.unit_conversions
    assert "M" in ki_res.unit_conversions
    assert "never an experimentally measured ki" in ki_res.interpretation.lower()

    # Round-trip inverse ΔG = RT ln(Ki)
    dg_res = calculate_delta_g_from_ki(ki_res.structured_values["ki_nM"], unit="nM")
    assert dg_res.status == "ok"
    assert dg_res.structured_values["delta_g_kcal_mol"] == pytest.approx(-10.59, abs=1e-4)

    # Unit conversions
    conv = convert_concentration_units(8460.0, "nM", "uM")
    assert conv.status == "ok"
    assert conv.structured_values["uM"] == pytest.approx(8.46, rel=1e-9)
    assert conv.structured_values["molar"] == pytest.approx(8.46e-6, rel=1e-9)


def test_hypergeometric_exact_against_scipy_and_bh_fdr():
    hyp = calculate_hypergeometric_ora(N=1896, K=45, n=14, k=4)
    assert hyp.status == "ok"
    scipy_p = float(hypergeom.sf(3, 1896, 45, 14))
    assert hyp.structured_values["ora_p_value"] == pytest.approx(scipy_p, rel=1e-9)
    assert hyp.structured_values["exact_probability"] == pytest.approx(float(hypergeom.pmf(4, 1896, 45, 14)), rel=1e-9)
    assert "not experimental proof that the pathway is activated" in hyp.interpretation.lower()

    # Benjamini-Hochberg test including non-monotone raw adjustment
    bh = calculate_benjamini_hochberg([0.04, 0.001, 0.25, 0.015], alpha=0.05)
    assert bh.status == "ok"
    rows = bh.structured_values["rows"]
    assert [r["p_value"] for r in rows] == [0.001, 0.015, 0.04, 0.25]
    assert rows[0]["fdr"] == pytest.approx(0.004, rel=1e-9)
    assert rows[1]["fdr"] == pytest.approx(0.03, rel=1e-9)
    assert rows[2]["fdr"] == pytest.approx((4 * 0.04) / 3, rel=1e-9)
    assert rows[3]["fdr"] == pytest.approx(0.25, rel=1e-9)
    assert bh.structured_values["significant_count"] == 2


def test_network_metrics_and_statistics_calculations():
    dens = calculate_network_density(14, 69)
    assert dens.status == "ok"
    assert dens.structured_values["max_edges"] == 91
    assert dens.structured_values["density"] == pytest.approx(138 / 182, rel=1e-9)

    deg = calculate_degree_centrality(13, 14)
    assert deg.status == "ok"
    assert deg.structured_values["degree_centrality"] == pytest.approx(1.0, rel=1e-9)

    close = calculate_closeness_centrality(5, 6.0)
    assert close.status == "ok"
    assert close.structured_values["closeness_centrality"] == pytest.approx(4.0 / 6.0, rel=1e-9)

    clust = calculate_clustering_coefficient(5, 6)
    assert clust.status == "ok"
    assert clust.structured_values["clustering_coefficient"] == pytest.approx(0.6, rel=1e-9)

    sample = [-10.59, -8.69, -8.45, -8.14, -7.59]
    stats = calculate_summary_statistics(sample, mode="sd")
    assert stats.status == "ok"
    assert stats.structured_values["mean"] == pytest.approx(statistics.mean(sample), rel=1e-9)
    assert stats.structured_values["sample_sd"] == pytest.approx(statistics.stdev(sample), rel=1e-9)
    assert stats.structured_values["population_sd"] == pytest.approx(statistics.pstdev(sample), rel=1e-9)

    prob = calculate_probability(3, 14)
    assert prob.status == "ok"
    assert prob.structured_values["probability"] == pytest.approx(3.0 / 14.0, rel=1e-9)


def test_missing_and_invalid_inputs_via_api():
    # Missing inputs: never invent values
    r_miss_ki = client.post("/api/assistant/chat", json={"message": "Calculate Ki", "history": []})
    assert r_miss_ki.status_code == 200
    assert "need:" in r_miss_ki.json()["answer"].lower()
    assert "-10.59" not in r_miss_ki.json()["answer"]
    assert "17.28" not in r_miss_ki.json()["answer"]

    r_miss_dens = client.post("/api/assistant/chat", json={"message": "Calculate network density", "history": []})
    assert r_miss_dens.status_code == 200
    assert "nodes (n) and edges (e)" in r_miss_dens.json()["answer"].lower()

    # Invalid inputs
    r_bad_temp = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate Ki if docking energy is -10.59 kcal/mol at -5 K", "history": []},
    )
    assert r_bad_temp.status_code == 200
    assert "greater than 0 k" in r_bad_temp.json()["answer"].lower()

    r_bad_conv = client.post(
        "/api/assistant/chat",
        json={"message": "Convert -5 uM to nM", "history": []},
    )
    assert r_bad_conv.status_code == 200
    assert "cannot be negative" in r_bad_conv.json()["answer"].lower()

    r_bad_dens = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate network density for 1 node and 5 edges", "history": []},
    )
    assert r_bad_dens.status_code == 200
    assert "n ≥ 2" in r_bad_dens.json()["answer"].lower()

    r_bad_hyp = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate hypergeometric p-value for N=100, K=10, n=5, k=8", "history": []},
    )
    assert r_bad_hyp.status_code == 200
    assert "k=8 must satisfy" in r_bad_hyp.json()["answer"].lower()


def test_formula_explanations_and_interactive_chat_flows(isolated_db):
    _seed_docking_and_ppi(isolated_db)

    # 1. Ki calculation + provenance match
    r_ki = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate Ki if docking energy is -10.59 kcal/mol", "history": []},
    )
    assert r_ki.status_code == 200
    ans_ki = r_ki.json()["answer"]
    assert "17.28 nm" in ans_ki.lower() or "17.3 nm" in ans_ki.lower()
    assert "ki = exp(δg / (r · t))" in ans_ki.lower() or "ki = exp(Δg / (r · t))" in ans_ki.lower()
    assert "never an experimentally measured ki" in ans_ki.lower()
    assert any(s["module"] == "FormulaEngine" for s in r_ki.json()["sources"])

    # 2. DB-driven Ki calculation using entity lookup
    r_db_ki = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate Ki for Quercetin against MMP13", "history": []},
    )
    assert r_db_ki.status_code == 200
    assert "quercetin–mmp13" in r_db_ki.json()["answer"].lower()
    assert "-9.12" in r_db_ki.json()["answer"]

    # 3. Network density for 14 nodes and 69 edges
    r_dens = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate network density for 14 nodes and 69 edges", "history": []},
    )
    assert r_dens.status_code == 200
    ans_dens = r_dens.json()["answer"]
    assert "0.7582" in ans_dens
    assert "75.82%" in ans_dens

    # 4. Enrichment p-value explanation & BH worked example
    r_ora = client.post(
        "/api/assistant/chat",
        json={"message": "Explain how the enrichment p-value is calculated", "history": []},
    )
    assert r_ora.status_code == 200
    ans_ora = r_ora.json()["answer"]
    assert "hypergeometric" in ans_ora.lower()
    assert "not proof of pathway activation" in ans_ora.lower()

    r_bh = client.post(
        "/api/assistant/chat",
        json={"message": "Show an example of Benjamini–Hochberg correction", "history": []},
    )
    assert r_bh.status_code == 200
    assert "worked illustrative example" in r_bh.json()["answer"].lower()

    # 5. Betweenness & statistical significance explanations
    r_bet = client.post(
        "/api/assistant/chat",
        json={"message": "Explain betweenness centrality", "history": []},
    )
    assert r_bet.status_code == 200
    assert "shortest paths" in r_bet.json()["answer"].lower()

    r_sig = client.post(
        "/api/assistant/chat",
        json={"message": "Explain statistical significance vs biological importance", "history": []},
    )
    assert r_sig.status_code == 200
    assert "does not measure effect size" in r_sig.json()["answer"].lower()


def test_formula_followup_questions(isolated_db):
    _seed_docking_and_ppi(isolated_db)
    history = [
        {"role": "user", "content": "Calculate Ki if docking energy is -10.59 kcal/mol"},
        {
            "role": "assistant",
            "content": "Equation: `Ki = exp(ΔG / (R · T))`. For -10.59 kcal/mol, estimated Ki is 17.28 nM.",
        },
    ]

    r_why = client.post(
        "/api/assistant/chat",
        json={"message": "Why do we use this formula?", "history": history},
    )
    assert r_why.status_code == 200
    assert "concentrations" in r_why.json()["answer"].lower()

    r_where = client.post(
        "/api/assistant/chat",
        json={"message": "Where did this number come from?", "history": history},
    )
    assert r_where.status_code == 200
    ans_where = r_where.json()["answer"]
    assert "curcumin–mmp13" in ans_where.lower()
    assert "universal gas constant" in ans_where.lower()

    r_simple = client.post(
        "/api/assistant/chat",
        json={"message": "Can you explain it more simply?", "history": history},
    )
    assert r_simple.status_code == 200
    assert "everyday analogy" in r_simple.json()["answer"].lower()

    r_another = client.post(
        "/api/assistant/chat",
        json={"message": "Can you solve another example?", "history": history},
    )
    assert r_another.status_code == 200
    assert "-9.12" in r_another.json()["answer"]  # 2nd record from seeded test DB!


def test_formula_gemini_receives_verified_python_calculation(isolated_db, monkeypatch):
    _seed_docking_and_ppi(isolated_db)
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {
                                    "text": (
                                        "Using `Ki = exp(ΔG / (R · T))`, `-10.59 kcal/mol` converts to an "
                                        "estimated Ki of **17.28 nM**. This is a computational estimate only."
                                    )
                                }
                            ]
                        }
                    }
                ]
            },
        )

    provider = GeminiLLMProvider(
        api_key="fake-gemini-key",
        model="gemini-2.5-flash",
        transport=httpx.MockTransport(handler),
    )
    monkeypatch.setattr(assistant_route, "get_llm_provider", lambda: provider)

    res = client.post(
        "/api/assistant/chat",
        json={"message": "Calculate Ki if docking energy is -10.59 kcal/mol", "history": []},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["mode"] == "llm"
    prompt_text = captured["body"]["contents"][-1]["parts"][0]["text"]
    assert "VERIFIED_FORMULA_AND_CALCULATION" in prompt_text
    assert "17.28 nM" in prompt_text
    assert "NEVER recompute" in captured["body"]["system_instruction"]["parts"][0]["text"]
