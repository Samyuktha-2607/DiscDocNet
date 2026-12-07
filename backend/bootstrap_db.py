"""Idempotent database bootstrap script for DiscDockNet deployment.

Populates a fresh or existing SQLite database from the bundled deployment export JSON
while preserving IDs, foreign-key relationships, and existing records without duplicates.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from database import BASE_DIR, Base, DB_PATH, PROJECT_ROOT, create_sqlite_engine
import models  # noqa: F401
from models import (
    Compound,
    CompoundTarget,
    DatasetUpload,
    DockingResult,
    GOResult,
    HubGene,
    KEGGResult,
    Protein,
    ProteinInteraction,
)

BUNDLED_EXPORT_PATH = BASE_DIR / "deployment_data" / "discdocknet_deployment_export.json"
REPO_EXPORT_PATH = PROJECT_ROOT / "datasets" / "deployment" / "discdocknet_deployment_export.json"


def resolve_deployment_export_path(explicit_path: Optional[Path] = None) -> Path:
    """Locate the deployment JSON export cross-platform across Render or local layouts."""
    if explicit_path is not None:
        return explicit_path
    env_path = os.getenv("DISCDOCKNET_DEPLOYMENT_EXPORT_PATH", "").strip()
    if env_path:
        return Path(env_path).expanduser()
    if BUNDLED_EXPORT_PATH.exists():
        return BUNDLED_EXPORT_PATH
    return REPO_EXPORT_PATH


def _parse_dt(value: Any) -> Optional[datetime]:
    if value is None or isinstance(value, datetime):
        return value
    text = str(value).strip()
    if not text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    return datetime.fromisoformat(text)


def _row_to_kwargs(row: Dict[str, Any], dt_fields: Tuple[str, ...]) -> Dict[str, Any]:
    data = dict(row)
    for field in dt_fields:
        if field in data:
            data[field] = _parse_dt(data[field])
    return data


def _upsert_idempotent_table(
    db: Session,
    model_cls: Any,
    rows: List[Dict[str, Any]],
    key_fn: Callable[[Any], Tuple[Any, ...]],
    dt_fields: Tuple[str, ...] = (),
    remap_fn: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> Tuple[int, int, Dict[int, int]]:
    """Insert missing rows preserving original IDs when unused, returning (inserted, skipped, id_map)."""
    existing_items = db.query(model_cls).all()
    existing_by_id: Dict[int, Any] = {item.id: item for item in existing_items}
    existing_by_key: Dict[Tuple[Any, ...], int] = {key_fn(item): item.id for item in existing_items}
    id_map: Dict[int, int] = {}

    inserted = 0
    skipped = 0

    for raw in rows:
        data = _row_to_kwargs(raw, dt_fields)
        if remap_fn is not None:
            remap_fn(data)

        orig_id = data.get("id")
        probe = model_cls(**{k: v for k, v in data.items() if k != "id"})
        nkey = key_fn(probe)

        if nkey in existing_by_key:
            if orig_id is not None:
                id_map[orig_id] = existing_by_key[nkey]
            skipped += 1
            continue

        if orig_id is not None and orig_id in existing_by_id:
            data.pop("id", None)

        instance = model_cls(**data)
        db.add(instance)
        db.flush()
        actual_id = instance.id
        if orig_id is not None:
            id_map[orig_id] = actual_id
        existing_by_id[actual_id] = instance
        existing_by_key[nkey] = actual_id
        inserted += 1

    return inserted, skipped, id_map


def bootstrap_session(
    db: Session,
    export_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Idempotently populate an open SQLAlchemy Session from the deployment JSON export."""
    resolved_export = resolve_deployment_export_path(export_path)
    if not resolved_export.exists():
        raise FileNotFoundError(f"Deployment export file not found: {resolved_export}")

    payload = json.loads(resolved_export.read_text(encoding="utf-8"))
    tables = payload.get("tables") or {}

    inserted_counts: Dict[str, int] = {}
    skipped_counts: Dict[str, int] = {}
    final_counts: Dict[str, int] = {}

    ins, skp, comp_id_map = _upsert_idempotent_table(
        db,
        Compound,
        tables.get("compounds", []),
        key_fn=lambda r: ((r.name or "").strip().lower(),),
        dt_fields=("created_at",),
    )
    inserted_counts["compounds"], skipped_counts["compounds"] = ins, skp

    ins, skp, prot_id_map = _upsert_idempotent_table(
        db,
        Protein,
        tables.get("proteins", []),
        key_fn=lambda r: ((r.gene_symbol or "").strip().upper(),),
        dt_fields=("created_at",),
    )
    inserted_counts["proteins"], skipped_counts["proteins"] = ins, skp

    ins, skp, upload_id_map = _upsert_idempotent_table(
        db,
        DatasetUpload,
        tables.get("dataset_uploads", []),
        key_fn=lambda r: (r.dataset_type, r.stored_filename, str(r.uploaded_at or "")),
        dt_fields=("uploaded_at",),
    )
    inserted_counts["dataset_uploads"], skipped_counts["dataset_uploads"] = ins, skp

    def _remap_fks(data: Dict[str, Any], has_comp_prot: bool = False) -> None:
        if has_comp_prot:
            if data.get("compound_id") in comp_id_map:
                data["compound_id"] = comp_id_map[data["compound_id"]]
            if data.get("protein_id") in prot_id_map:
                data["protein_id"] = prot_id_map[data["protein_id"]]
        if data.get("dataset_upload_id") in upload_id_map:
            data["dataset_upload_id"] = upload_id_map[data["dataset_upload_id"]]

    ins, skp, _ = _upsert_idempotent_table(
        db,
        CompoundTarget,
        tables.get("compound_targets", []),
        key_fn=lambda r: (
            (r.compound_name or "").strip().lower(),
            (r.gene_symbol or "").strip().upper(),
            r.interaction_type or "",
            r.activity_type or "",
            r.activity_value,
            r.activity_units or "",
            r.assay_id or "",
            r.pmid or "",
            r.source_record_id or "",
            r.evidence_source or "",
        ),
        remap_fn=lambda d: _remap_fks(d, has_comp_prot=True),
    )
    inserted_counts["compound_targets"], skipped_counts["compound_targets"] = ins, skp

    ins, skp, _ = _upsert_idempotent_table(
        db,
        DockingResult,
        tables.get("docking_results", []),
        key_fn=lambda r: (
            (r.compound_name or "").strip().lower(),
            (r.target_gene or "").strip().upper(),
            r.pdb_id or "",
            r.docking_software or "",
            r.binding_energy,
            r.run_number,
        ),
        dt_fields=("created_at",),
        remap_fn=lambda d: _remap_fks(d, has_comp_prot=True),
    )
    inserted_counts["docking_results"], skipped_counts["docking_results"] = ins, skp

    ins, skp, _ = _upsert_idempotent_table(
        db,
        ProteinInteraction,
        tables.get("protein_interactions", []),
        key_fn=lambda r: (
            (r.protein_a or "").strip().upper(),
            (r.protein_b or "").strip().upper(),
            r.combined_score,
            r.interaction_source or "",
        ),
        remap_fn=lambda d: _remap_fks(d, has_comp_prot=False),
    )
    inserted_counts["protein_interactions"], skipped_counts["protein_interactions"] = ins, skp

    ins, skp, _ = _upsert_idempotent_table(
        db,
        HubGene,
        tables.get("hub_genes", []),
        key_fn=lambda r: (
            (r.gene_symbol or "").strip().upper(),
            r.algorithm or "",
            r.ranking,
            r.centrality_score,
        ),
        remap_fn=lambda d: _remap_fks(d, has_comp_prot=False),
    )
    inserted_counts["hub_genes"], skipped_counts["hub_genes"] = ins, skp

    ins, skp, _ = _upsert_idempotent_table(
        db,
        GOResult,
        tables.get("go_results", []),
        key_fn=lambda r: (r.category or "", r.term_id or "", r.p_value, r.source or ""),
        remap_fn=lambda d: _remap_fks(d, has_comp_prot=False),
    )
    inserted_counts["go_results"], skipped_counts["go_results"] = ins, skp

    ins, skp, _ = _upsert_idempotent_table(
        db,
        KEGGResult,
        tables.get("kegg_results", []),
        key_fn=lambda r: (r.pathway_id or "", r.p_value, r.source or ""),
        remap_fn=lambda d: _remap_fks(d, has_comp_prot=False),
    )
    inserted_counts["kegg_results"], skipped_counts["kegg_results"] = ins, skp

    total_inserted = sum(inserted_counts.values())
    if total_inserted > 0:
        db.commit()
    else:
        db.rollback()

    model_map = {
        "compounds": Compound,
        "proteins": Protein,
        "dataset_uploads": DatasetUpload,
        "compound_targets": CompoundTarget,
        "docking_results": DockingResult,
        "protein_interactions": ProteinInteraction,
        "hub_genes": HubGene,
        "go_results": GOResult,
        "kegg_results": KEGGResult,
    }
    for tname, mcls in model_map.items():
        final_counts[tname] = db.query(mcls).count()

    return {
        "export_path": str(resolved_export),
        "inserted_counts": inserted_counts,
        "skipped_counts": skipped_counts,
        "final_counts": final_counts,
        "total_inserted": total_inserted,
        "total_skipped": sum(skipped_counts.values()),
        "total_final": sum(final_counts.values()),
    }


def bootstrap_database(
    db_path: Path = DB_PATH,
    export_path: Optional[Path] = None,
    target_engine: Optional[Engine] = None,
) -> Dict[str, Any]:
    """Create schema, apply migrations, and idempotently import deployment export data."""
    from init_db import ensure_schema_migrations

    owns_engine = target_engine is None
    active_engine = target_engine if target_engine is not None else create_sqlite_engine(db_path)

    Base.metadata.create_all(bind=active_engine)
    ensure_schema_migrations(active_engine)
    SessionFactory = sessionmaker(autocommit=False, autoflush=False, bind=active_engine)

    db = SessionFactory()
    try:
        summary = bootstrap_session(db=db, export_path=export_path)
        summary["db_path"] = str(db_path) if owns_engine else str(active_engine.url)
        return summary
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
        if owns_engine:
            active_engine.dispose()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Idempotently populate a DiscDockNet SQLite database from the deployment JSON export."
    )
    parser.add_argument("--db-path", type=Path, default=DB_PATH)
    parser.add_argument("--export-path", type=Path, default=None)
    args = parser.parse_args()

    summary = bootstrap_database(db_path=args.db_path, export_path=args.export_path)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
