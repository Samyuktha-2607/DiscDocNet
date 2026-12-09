"""Read-only exporter for creating DiscDockNet's deployment data snapshot JSON.

Reads backend/discdocknet.db strictly in read-only URI mode and writes all 9 tables
in parent-to-child foreign-key order without modifying the source database.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from typing import Any, Dict, List

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
DEFAULT_DB_PATH = BACKEND_DIR / "discdocknet.db"
DEFAULT_EXPORT_PATH = PROJECT_ROOT / "datasets" / "deployment" / "discdocknet_deployment_export.json"

EXPORT_TABLE_ORDER: List[str] = [
    "compounds",
    "proteins",
    "dataset_uploads",
    "compound_targets",
    "docking_results",
    "protein_interactions",
    "hub_genes",
    "go_results",
    "kegg_results",
]


def _normalize_row(table: str, row_dict: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(row_dict)
    # SQLite stores Boolean columns as 0/1; convert explicitly for schema clarity.
    if table in {"go_results", "kegg_results"} and "is_significant" in out and out["is_significant"] is not None:
        out["is_significant"] = bool(out["is_significant"])
    return out


def export_database(db_path: Path = DEFAULT_DB_PATH, export_path: Path = DEFAULT_EXPORT_PATH) -> Dict[str, Any]:
    """Export all DiscDockNet tables cleanly using a read-only SQLite connection."""
    if not db_path.exists():
        raise FileNotFoundError(f"Source database not found: {db_path}")

    ro_uri = db_path.resolve().as_uri() + "?mode=ro"
    con = sqlite3.connect(ro_uri, uri=True)
    con.row_factory = sqlite3.Row
    try:
        existing_tables = {
            r[0]
            for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }
        missing = [t for t in EXPORT_TABLE_ORDER if t not in existing_tables]
        if missing:
            raise RuntimeError(f"Missing expected table(s) in source DB: {missing}")

        tables_payload: Dict[str, List[Dict[str, Any]]] = {}
        counts: Dict[str, int] = {}
        for table in EXPORT_TABLE_ORDER:
            rows = con.execute(f"SELECT * FROM {table} ORDER BY id ASC").fetchall()
            normalized = [_normalize_row(table, dict(r)) for r in rows]
            tables_payload[table] = normalized
            counts[table] = len(normalized)
    finally:
        con.close()

    payload: Dict[str, Any] = {
        "metadata": {
            "format_version": "1.0",
            "exported_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_database": db_path.name,
            "table_order": EXPORT_TABLE_ORDER,
            "record_counts": counts,
            "total_records": sum(counts.values()),
        },
        "tables": tables_payload,
    }

    export_path.parent.mkdir(parents=True, exist_ok=True)
    export_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "export_path": str(export_path),
        "export_sha256": hashlib.sha256(export_path.read_bytes()).hexdigest(),
        "counts": counts,
        "total_records": payload["metadata"]["total_records"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Export DiscDockNet SQLite records cleanly for deployment.")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH)
    parser.add_argument("--export-path", type=Path, default=DEFAULT_EXPORT_PATH)
    args = parser.parse_args()

    result = export_database(db_path=args.db_path, export_path=args.export_path)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
