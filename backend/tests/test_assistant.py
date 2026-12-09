"""Tests for the DiscDockNet AI Research Assistant tutor behavior, retrieval, provider, and API."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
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
from routes import assistant as assistant_route  # noqa: E402
from services import import_service  # noqa: E402
from services.chatbot_prompt import SYSTEM_PROMPT, build_user_prompt  # noqa: E402
from services.chatbot_retrieval import retrieve_project_context  # noqa: E402
from services.llm_provider import GeminiLLMProvider  # noqa: E402
from services.seed_data import seed_reference_data  # noqa: E402


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(import_service, "UPLOADS_DIR", tmp_path / "uploads")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.delenv("DISCDOCKNET_LLM_PROVIDER", raising=False)

    test_db_path = tmp_path / "test_assistant.db"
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


def _seed_sample_datasets(db_session_factory):
    docking_csv = (
        "compound_name,target_gene,pdb_id,binding_energy,hydrogen_bond_count,status\n"
        "Quercetin,MMP13,2OW9,-9.12,4,completed\n"
        "Curcumin,MMP13,2OW9,-8.40,3,completed\n"
    )
    r_dock = client.post(
        "/api/docking/upload",
        data={"source": "Test AutoDock Batch", "replace_mode": "replace"},
        files={"file": ("dock.csv", docking_csv.encode("utf-8"), "text/csv")},
    )
    assert r_dock.status_code == 200

    ct_csv = (
        "compound_name,gene_symbol,interaction_type,confidence_score,evidence_source,activity_type,activity_value,activity_units,assay_id,pmid,source_record_id\n"
        "Quercetin,MMP13,Enzyme inhibition,,ChEMBL,IC50,8460.0,nM,CHEMBL2051217,22658537,REC_Q_MMP13\n"
        "Curcumin,STAT3,Direct covalent binding,,PubMed Central (PMC5913338),,,,,29686295,PMC5913338\n"
    )
    r_ct = client.post(
        "/api/datasets/upload/compound_targets",
        data={"source": "Curated Test", "replace_mode": "append"},
        files={"file": ("ct.csv", ct_csv.encode("utf-8"), "text/csv")},
    )
    assert r_ct.status_code == 200

    db = db_session_factory()
    try:
        db.add_all(
            [
                models.GOResult(
                    category="BP",
                    term_id="GO:0030198",
                    term_name="extracellular matrix organization",
                    gene_count=6,
                    p_value=1.2e-7,
                    fdr=3.4e-5,
                    genes="MMP13,ADAMTS5,COL2A1,ACAN",
                    is_significant=True,
                    source="Test g:Profiler",
                ),
                models.GOResult(
                    category="BP",
                    term_id="GO:0006954",
                    term_name="inflammatory response",
                    gene_count=7,
                    p_value=4.5e-6,
                    fdr=1.1e-4,
                    genes="TNF,IL6,IL1B,NLRP3",
                    is_significant=True,
                    source="Test g:Profiler",
                ),
                models.ProteinInteraction(
                    protein_a="TNF",
                    protein_b="IL6",
                    combined_score=0.99,
                    interaction_source="STRING",
                ),
                models.HubGene(
                    gene_symbol="TNF",
                    protein_name="Tumor necrosis factor",
                    ranking=1,
                    centrality_score=14.0,
                    algorithm="Consensus",
                ),
            ]
        )
        db.commit()
    finally:
        db.close()


def test_assistant_status_unconfigured_and_live_counts():
    res = client.get("/api/assistant/status")
    assert res.status_code == 200
    data = res.json()
    assert data["provider"] == "gemini"
    assert data["configured"] is False
    assert data["api_key_env_var"] == "GEMINI_API_KEY"
    assert "Gemini Pro" in data["status_message"]
    assert data["dataset_counts"]["compounds"] == 5
    assert data["dataset_counts"]["proteins"] == 14
    assert data["dataset_counts"]["docking_results"] == 0
    assert len(data["suggested_questions"]) == 8


def test_assistant_rejects_blank_message():
    res = client.post("/api/assistant/chat", json={"message": "   ", "history": []})
    assert res.status_code == 422


def test_simple_conceptual_explanations_without_dumping_tables(isolated_db):
    _seed_sample_datasets(isolated_db)

    res_dock = client.post(
        "/api/assistant/chat",
        json={"message": "What is molecular docking?", "history": []},
    )
    assert res_dock.status_code == 200
    ans_dock = res_dock.json()["answer"]
    assert "lock" in ans_dock.lower()
    assert "AutoDock 4.2.6" in ans_dock
    assert "not proof" in ans_dock.lower() or "prioritization" in ans_dock.lower()
    # Must NOT dump raw database sections for a conceptual question
    assert "Latest Upload Provenance" not in ans_dock
    assert len(res_dock.json()["sources"]) <= 2

    res_ivdd = client.post(
        "/api/assistant/chat",
        json={"message": "What is intervertebral disc degeneration?", "history": []},
    )
    assert res_ivdd.status_code == 200
    ans_ivdd = res_ivdd.json()["answer"]
    assert "shock absorber" in ans_ivdd.lower()
    assert "collagen" in ans_ivdd.lower()
    assert "not proven clinical therapies" in ans_ivdd.lower()


def test_interpretation_of_actual_docking_results(isolated_db):
    _seed_sample_datasets(isolated_db)

    res = client.post(
        "/api/assistant/chat",
        json={"message": "Which compound had the best docking score against MMP13?", "history": []},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["mode"] == "db_fallback_unconfigured"
    # Dynamically pulled from isolated DB (-9.12), not hardcoded production (-10.59)
    assert "-9.12 kcal/mol" in data["answer"]
    assert "Quercetin" in data["answer"]
    assert "8460.0 nM" in data["answer"]
    assert "computational predictions" in data["answer"].lower()
    assert "Molecular Docking Results Retrieved" not in data["answer"]


def test_go_enrichment_explanation_synthesizes_themes(isolated_db):
    _seed_sample_datasets(isolated_db)

    res = client.post(
        "/api/assistant/chat",
        json={"message": "What does GO enrichment tell us?", "history": []},
    )
    assert res.status_code == 200
    data = res.json()
    ans = data["answer"]
    assert "extracellular matrix organization" in ans.lower()
    assert "not causality" in ans.lower()
    # Scoped only to GO enrichment, no unrelated docking dumps
    assert "docking" not in ans.lower()


def test_followup_questions_and_numeric_resolution(isolated_db):
    _seed_sample_datasets(isolated_db)

    db_ctx = isolated_db()
    try:
        ctx_why = retrieve_project_context(
            db_ctx,
            question="Why did we use AutoDock?",
            history=[
                {"role": "user", "content": "What is molecular docking?"},
                {"role": "assistant", "content": "Molecular docking simulates how ligands fit protein pockets."},
            ],
        )
        assert ctx_why.question_type == "technical"
        assert "docking" in ctx_why.intents
    finally:
        db_ctx.close()

    r_why = client.post(
        "/api/assistant/chat",
        json={
            "message": "Why did we use AutoDock?",
            "history": [
                {"role": "user", "content": "What is molecular docking?"},
                {"role": "assistant", "content": "Molecular docking simulates ligand binding in 3D."},
            ],
        },
    )
    assert r_why.status_code == 200
    assert "AutoDock 4.2.6" in r_why.json()["answer"]

    # Numeric follow-up referencing test DB docking energy (-9.12)
    r_num = client.post(
        "/api/assistant/chat",
        json={
            "message": "What does -9.12 mean?",
            "history": [
                {"role": "user", "content": "Which compound had the best docking score against MMP13?"},
                {"role": "assistant", "content": "Quercetin had -9.12 kcal/mol against MMP13."},
            ],
        },
    )
    assert r_num.status_code == 200
    ans_num = r_num.json()["answer"]
    assert "-9.12 kcal/mol" in ans_num
    assert "Quercetin" in ans_num
    assert "MMP13" in ans_num
    assert "*in silico* prediction" in ans_num.lower()


def test_missing_data_and_no_fabricated_results():
    # Fresh DB with 0 docking, 0 compound_targets, 0 GO, 0 PPI, 0 hub genes
    res_missing_entity = client.post(
        "/api/assistant/chat",
        json={"message": "What docking and experimental data do we have for Baicalein and SOX9?", "history": []},
    )
    assert res_missing_entity.status_code == 200
    ans = res_missing_entity.json()["answer"]
    assert "no curated experimental compound–target association records" in ans.lower()
    assert "SOX9" in ans
    assert "no imported" in ans.lower()
    # Must NOT invent numbers like -10.59 or fake PMIDs
    assert "-10.59" not in ans
    assert "8460" not in ans

    res_missing_go = client.post(
        "/api/assistant/chat",
        json={"message": "What does GO enrichment tell us?", "history": []},
    )
    assert res_missing_go.status_code == 200
    assert "no go enrichment results are currently imported" in res_missing_go.json()["answer"].lower()


def test_scientific_limitations_and_prompt_guardrails(isolated_db):
    _seed_sample_datasets(isolated_db)

    res = client.post(
        "/api/assistant/chat",
        json={"message": "What are the limitations of our research?", "history": []},
    )
    assert res.status_code == 200
    ans = res.json()["answer"]
    assert "computational" in ans.lower() or "predictions" in ans.lower()
    assert "bioavailability" in ans.lower()
    assert "treats or cures ivdd" in ans.lower()
    # Prompt guardrail verification
    assert "Never invent or guess docking scores" in SYSTEM_PROMPT
    assert "Never claim or imply that any nutraceutical compound treats, prevents, or cures IVDD" in SYSTEM_PROMPT

    ctx = retrieve_project_context(isolated_db(), question="What is molecular docking?")
    prompt = build_user_prompt(ctx)
    assert "Do NOT copy or dump verbatim" in prompt


def test_assistant_gemini_provider_with_mock_transport(isolated_db, monkeypatch):
    _seed_sample_datasets(isolated_db)
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["api_key"] = request.headers.get("x-goog-api-key")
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
                                        "Quercetin had the strongest predicted AutoDock 4.2.6 fit against **MMP13** "
                                        "at **-9.12 kcal/mol**, suggesting favorable pocket geometry. Remember that this is an "
                                        "*in silico* simulation, distinct from experimental IC50 = 8460.0 nM."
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
        json={
            "message": "Which compound had the best docking score against MMP13?",
            "history": [{"role": "user", "content": "Hello"}, {"role": "assistant", "content": "Hi!"}],
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["mode"] == "llm"
    assert data["configured"] is True
    assert data["error"] is None
    assert "-9.12 kcal/mol" in data["answer"]
    assert captured["api_key"] == "fake-gemini-key"
    assert captured["body"]["generationConfig"]["maxOutputTokens"] == 2048
    assert "INTERNAL_EVIDENCE_CONTEXT" in captured["body"]["contents"][-1]["parts"][0]["text"]


def test_assistant_handles_gemini_auth_and_rate_limit_errors(isolated_db, monkeypatch):
    _seed_sample_datasets(isolated_db)

    bad_key_provider = GeminiLLMProvider(
        api_key="invalid-secret-token-xyz",
        transport=httpx.MockTransport(
            lambda _r: httpx.Response(403, json={"error": {"message": "API key not valid"}})
        ),
    )
    monkeypatch.setattr(assistant_route, "get_llm_provider", lambda: bad_key_provider)

    r_auth = client.post("/api/assistant/chat", json={"message": "What is DiscDockNet?"})
    assert r_auth.status_code == 200
    d_auth = r_auth.json()
    assert d_auth["mode"] == "db_fallback_error"
    assert d_auth["configured"] is False
    assert "authentication/permission error" in d_auth["error"]
    assert "invalid-secret-token-xyz" not in d_auth["error"]

    quota_provider = GeminiLLMProvider(
        api_key="valid-format-key",
        fallback_model=None,
        retry_delay_seconds=0.0,
        transport=httpx.MockTransport(
            lambda _r: httpx.Response(429, json={"error": {"message": "Quota exceeded"}})
        ),
    )
    monkeypatch.setattr(assistant_route, "get_llm_provider", lambda: quota_provider)

    r_quota = client.post("/api/assistant/chat", json={"message": "What are hub genes?"})
    assert r_quota.status_code == 200
    d_quota = r_quota.json()
    assert d_quota["mode"] == "db_fallback_error"
    assert d_quota["configured"] is True
    assert "429" in d_quota["error"]


def test_assistant_rejects_unsupported_provider(monkeypatch):
    monkeypatch.setenv("DISCDOCKNET_LLM_PROVIDER", "unknown_provider")
    st = client.get("/api/assistant/status")
    assert st.status_code == 200
    assert st.json()["configured"] is False

    chat = client.post("/api/assistant/chat", json={"message": "What is DiscDockNet?"})
    assert chat.status_code == 503


def test_assistant_retries_on_503_and_uses_fallback_model(isolated_db, monkeypatch):
    _seed_sample_datasets(isolated_db)
    calls = []

    def fallback_handler(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if "gemini-3.5-flash-lite" in str(request.url):
            return httpx.Response(503, json={"error": {"message": "High demand"}})
        return httpx.Response(
            200,
            json={"candidates": [{"content": {"parts": [{"text": "Recovered cleanly on fallback model."}]}}]},
        )

    provider = GeminiLLMProvider(
        api_key="fake-key",
        model="gemini-3.5-flash-lite",
        fallback_model="gemini-flash-lite-latest",
        retry_delay_seconds=0.0,
        transport=httpx.MockTransport(fallback_handler),
    )
    monkeypatch.setattr(assistant_route, "get_llm_provider", lambda: provider)

    res = client.post("/api/assistant/chat", json={"message": "What is DiscDockNet?"})
    assert res.status_code == 200
    data = res.json()
    assert data["mode"] == "llm"
    assert data["model"] == "gemini-flash-lite-latest"
    assert data["error"] is None
    assert "Recovered cleanly" in data["answer"]
    assert len(calls) == 3  # 2 tries on primary (503) + 1 try on fallback (200)
