"""Deployment readiness tests for Render startup, idempotent bootstrap, DB path, and CORS."""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest
from sqlalchemy import create_engine

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from bootstrap_db import BUNDLED_EXPORT_PATH, resolve_deployment_export_path  # noqa: E402
from database import BASE_DIR, resolve_db_path  # noqa: E402
from init_db import init_database  # noqa: E402
from main import get_cors_origins  # noqa: E402


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_configurable_db_path_and_bundled_export_exist(tmp_path):
    assert resolve_db_path("") == BASE_DIR / "discdocknet.db"
    custom = tmp_path / "nested" / "custom.db"
    assert resolve_db_path(str(custom)) == custom
    assert resolve_db_path("relative/test.db") == (BASE_DIR / "relative/test.db").resolve()

    export_path = resolve_deployment_export_path()
    assert export_path.exists()
    assert export_path == BUNDLED_EXPORT_PATH


def test_init_database_bootstraps_and_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.delenv("DISCDOCKNET_AUTO_BOOTSTRAP", raising=False)
    fresh_db = tmp_path / "fresh_deploy.db"
    eng = create_engine(f"sqlite:///{fresh_db}", connect_args={"check_same_thread": False})
    try:
        first = init_database(target_engine=eng)
        assert first["total_inserted"] == 3033
        assert first["total_skipped"] == 0
        assert first["final_counts"] == {
            "compounds": 5,
            "proteins": 14,
            "dataset_uploads": 10,
            "compound_targets": 4,
            "docking_results": 25,
            "protein_interactions": 69,
            "hub_genes": 70,
            "go_results": 2709,
            "kegg_results": 127,
        }

        # Second call simulates container/service restart
        second = init_database(target_engine=eng)
        assert second["total_inserted"] == 0
        assert second["total_skipped"] == 3033
        assert second["total_final"] == 3033
    finally:
        eng.dispose()


def test_configurable_cors_origins(monkeypatch):
    monkeypatch.setenv("CORS_ORIGINS", "https://discdocknet.onrender.com/, https://eval.example.org ")
    monkeypatch.setenv("FRONTEND_URL", "https://preview.onrender.com/")
    origins = get_cors_origins()
    assert "http://localhost:5173" in origins
    assert "https://discdocknet.onrender.com" in origins
    assert "https://eval.example.org" in origins
    assert "https://preview.onrender.com" in origins


def test_backend_starts_with_render_port_and_bootstraps_fresh_db(tmp_path):
    port = _free_port()
    deploy_db = tmp_path / "render_sim" / "discdocknet.db"
    env = os.environ.copy()
    env["PORT"] = str(port)
    env["DISCDOCKNET_DB_PATH"] = str(deploy_db)
    env["CORS_ORIGINS"] = "https://discdocknet-eval.onrender.com/"
    env["GEMINI_API_KEY"] = ""

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", str(port)],
        cwd=str(BACKEND_DIR),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        base_url = f"http://127.0.0.1:{port}"
        healthy = False
        for _ in range(40):
            if proc.poll() is not None:
                break
            try:
                r = httpx.get(f"{base_url}/api/health", timeout=1.5)
                if r.status_code == 200:
                    healthy = True
                    break
            except httpx.HTTPError:
                time.sleep(0.25)

        if not healthy:
            out = proc.stdout.read() if proc.stdout else ""
            pytest.fail(f"Uvicorn failed to become healthy on PORT={port}. Output:\n{out}")

        dash = httpx.get(
            f"{base_url}/api/dashboard",
            headers={"Origin": "https://discdocknet-eval.onrender.com"},
            timeout=5.0,
        )
        assert dash.status_code == 200
        assert dash.headers.get("access-control-allow-origin") == "https://discdocknet-eval.onrender.com"
        payload = dash.json()
        assert payload["compounds_count"] == 5
        assert payload["proteins_count"] == 14
        assert payload["compound_target_count"] == 4
        assert payload["docking_records_count"] == 25
        assert payload["ppi_edges_count"] == 69
        assert payload["hub_genes_count"] == 14
        assert payload["go_terms_count"] == 2709
        assert payload["kegg_pathways_count"] == 127

        st = httpx.get(f"{base_url}/api/assistant/status", timeout=5.0)
        assert st.status_code == 200
        assert st.json()["dataset_counts"]["docking_results"] == 25
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
