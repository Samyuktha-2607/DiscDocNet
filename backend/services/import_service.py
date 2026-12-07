"""Validated CSV, TSV, and JSON dataset ingestion for DiscDockNet.

Preserves every uploaded file on disk, validates schema and numeric types,
and rejects malformed inputs with explicit error messages.
"""

from __future__ import annotations

import json
import math
import os
import re
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from database import PROJECT_ROOT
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

UPLOADS_DIR = Path(
    os.getenv("DISCDOCKNET_UPLOADS_DIR") or (PROJECT_ROOT / "datasets" / "uploads")
).expanduser()


def _sanitize_filename(name: str) -> str:
    base = Path(name).name
    return re.sub(r"[^A-Za-z0-9._-]", "_", base) or "upload.csv"


def _normalize_col(col: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", col.strip().lstrip("#").lower()).strip("_")


def _detect_format(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".csv":
        return "csv"
    if ext in {".tsv", ".tab", ".txt"}:
        return "tsv"
    if ext == ".json":
        return "json"
    raise HTTPException(
        status_code=400,
        detail=f"Unsupported file format '{ext or 'unknown'}'. Upload a .csv, .tsv, or .json file.",
    )


def _save_original_file(dataset_type: str, filename: str, raw_bytes: bytes) -> Tuple[str, Path]:
    target_dir = UPLOADS_DIR / dataset_type
    target_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_name = _sanitize_filename(filename)
    stored_filename = f"{ts}_{safe_name}"
    stored_path = target_dir / stored_filename
    stored_path.write_bytes(raw_bytes)
    return stored_filename, stored_path


def _decode_tabular_bytes(raw_bytes: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise HTTPException(
        status_code=400,
        detail="Unable to decode uploaded file as UTF-8 or Windows-1252 text.",
    )


def _read_tabular(raw_bytes: bytes, file_format: str) -> pd.DataFrame:
    if not raw_bytes or not raw_bytes.strip():
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    sep = "\t" if file_format == "tsv" else ","
    try:
        decoded_text = _decode_tabular_bytes(raw_bytes)
        df = pd.read_csv(StringIO(decoded_text), sep=sep, dtype=str, keep_default_na=False)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse {file_format.upper()} file: {exc}") from exc

    if df.empty or len(df.columns) == 0:
        raise HTTPException(status_code=400, detail="Uploaded dataset contains no data rows.")

    # Normalize column headers while detecting collisions
    col_map: Dict[str, str] = {}
    for col in df.columns:
        norm = _normalize_col(str(col))
        if norm and norm not in col_map.values():
            col_map[col] = norm
    df = df.rename(columns=col_map)
    return df


def _resolve_column(df: pd.DataFrame, aliases: List[str]) -> Optional[str]:
    for alias in aliases:
        if alias in df.columns:
            return alias
    return None


def _require_columns(df: pd.DataFrame, field_aliases: Dict[str, List[str]]) -> Dict[str, str]:
    resolved: Dict[str, str] = {}
    missing: List[str] = []
    for canonical, aliases in field_aliases.items():
        found = _resolve_column(df, aliases)
        if found is None:
            missing.append(f"{canonical} (accepted: {', '.join(aliases)})")
        else:
            resolved[canonical] = found
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required column(s): {'; '.join(missing)}. Found columns: {list(df.columns)}",
        )
    return resolved


def _parse_float(val: Any, field_name: str, row_num: int, required: bool = False) -> Optional[float]:
    text = str(val).strip() if val is not None else ""
    if text == "" or text.lower() in {"na", "nan", "null", "none", "-"}:
        if required:
            raise HTTPException(
                status_code=400,
                detail=f"Row {row_num}: '{field_name}' is required and must be numeric.",
            )
        return None
    try:
        return float(text)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Row {row_num}: invalid numeric value '{text}' for '{field_name}'.",
        ) from exc


def _parse_int(val: Any, field_name: str, row_num: int, required: bool = False) -> Optional[int]:
    text = str(val).strip() if val is not None else ""
    if text == "" or text.lower() in {"na", "nan", "null", "none", "-"}:
        if required:
            raise HTTPException(
                status_code=400,
                detail=f"Row {row_num}: '{field_name}' is required and must be an integer.",
            )
        return None
    try:
        return int(float(text))
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Row {row_num}: invalid integer value '{text}' for '{field_name}'.",
        ) from exc


def _parse_str(val: Any, field_name: str, row_num: int, required: bool = False) -> Optional[str]:
    text = str(val).strip() if val is not None else ""
    if text == "" or text.lower() in {"na", "nan", "null", "none"}:
        if required:
            raise HTTPException(
                status_code=400,
                detail=f"Row {row_num}: '{field_name}' cannot be empty.",
            )
        return None
    return text


def _normalize_go_category(raw_cat: str, row_num: int) -> str:
    val = raw_cat.strip().upper()
    mapping = {
        "BP": "BP",
        "GO_BP": "BP",
        "BIOLOGICAL PROCESS": "BP",
        "BIOLOGICAL_PROCESS": "BP",
        "GOTERM_BP_DIRECT": "BP",
        "MF": "MF",
        "GO_MF": "MF",
        "MOLECULAR FUNCTION": "MF",
        "MOLECULAR_FUNCTION": "MF",
        "GOTERM_MF_DIRECT": "MF",
        "CC": "CC",
        "GO_CC": "CC",
        "CELLULAR COMPONENT": "CC",
        "CELLULAR_COMPONENT": "CC",
        "GOTERM_CC_DIRECT": "CC",
    }
    if val in mapping:
        return mapping[val]
    raise HTTPException(
        status_code=400,
        detail=f"Row {row_num}: unrecognized GO category '{raw_cat}'. Expected BP, MF, or CC.",
    )


def _create_upload_record(
    db: Session,
    dataset_type: str,
    original_filename: str,
    stored_filename: str,
    stored_path: Path,
    file_format: str,
    source: str,
    replace_mode: str,
    notes: Optional[str],
) -> DatasetUpload:
    upload = DatasetUpload(
        dataset_type=dataset_type,
        original_filename=original_filename,
        stored_filename=stored_filename,
        stored_path=str(stored_path),
        file_format=file_format,
        source=source or "User Upload",
        row_count=0,
        replace_mode=replace_mode,
        notes=notes,
    )
    db.add(upload)
    db.flush()
    return upload


def import_docking_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "AutoDock 4.2.6 Import",
    replace_mode: str = "replace",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    file_format = _detect_format(filename)
    if file_format == "json":
        raise HTTPException(status_code=400, detail="Docking results require a CSV or TSV file.")
    df = _read_tabular(raw_bytes, file_format)

    req_map = _require_columns(
        df,
        {
            "compound_name": ["compound_name", "compound", "ligand", "ligand_name"],
            "target_gene": ["target_gene", "gene_symbol", "target", "protein", "receptor"],
            "binding_energy": [
                "binding_energy",
                "binding_affinity",
                "affinity",
                "vina_affinity",
                "autodock_score",
                "energy",
                "score",
            ],
        },
    )

    opt_cols = {
        "target_protein": _resolve_column(df, ["target_protein", "protein_name"]),
        "pdb_id": _resolve_column(df, ["pdb_id", "pdb"]),
        "docking_software": _resolve_column(df, ["docking_software", "software", "tool"]),
        "rmsd": _resolve_column(df, ["rmsd", "rmsd_ref"]),
        "rmsd_lb": _resolve_column(df, ["rmsd_lb", "rmsd_lower"]),
        "rmsd_ub": _resolve_column(df, ["rmsd_ub", "rmsd_upper"]),
        "ki": _resolve_column(df, ["inhibition_constant_ki", "ki", "ki_value"]),
        "hydrogen_bonds": _resolve_column(df, ["hydrogen_bonds", "h_bonds", "hbonds"]),
        "hydrogen_bond_count": _resolve_column(df, ["hydrogen_bond_count", "hbond_count", "num_hbonds"]),
        "interacting_residues": _resolve_column(df, ["interacting_residues", "residues"]),
        "interaction_details": _resolve_column(df, ["interaction_details", "interactions", "details"]),
        "grid_center": _resolve_column(df, ["grid_center"]),
        "grid_size": _resolve_column(df, ["grid_size"]),
        "run_number": _resolve_column(df, ["run_number", "run", "pose"]),
        "status": _resolve_column(df, ["status", "experiment_status"]),
    }

    compounds_by_name = {c.name.lower(): c for c in db.query(Compound).all()}
    proteins_by_gene = {p.gene_symbol.upper(): p for p in db.query(Protein).all()}

    rows_to_insert: List[DockingResult] = []
    warnings: List[str] = []

    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        comp_name = _parse_str(row[req_map["compound_name"]], "compound_name", row_num, required=True)
        gene = _parse_str(row[req_map["target_gene"]], "target_gene", row_num, required=True)
        raw_status = (
            _parse_str(row[opt_cols["status"]], "status", row_num) if opt_cols["status"] else None
        )
        row_status = (raw_status or "completed").strip().lower()
        if row_status not in {"completed", "failed", "incomplete"}:
            row_status = "completed"
        energy = _parse_float(
            row[req_map["binding_energy"]],
            "binding_energy",
            row_num,
            required=(row_status == "completed"),
        )

        comp_obj = compounds_by_name.get(comp_name.lower())
        prot_obj = proteins_by_gene.get(gene.upper())
        if comp_obj is None:
            warnings.append(f"Row {row_num}: Compound '{comp_name}' is not in the 5 reference compounds.")
        if prot_obj is None:
            warnings.append(f"Row {row_num}: Target '{gene}' is not in the reference IVDD protein catalog.")

        target_protein = (
            _parse_str(row[opt_cols["target_protein"]], "target_protein", row_num)
            if opt_cols["target_protein"]
            else (prot_obj.protein_name if prot_obj else None)
        )
        pdb_id = (
            _parse_str(row[opt_cols["pdb_id"]], "pdb_id", row_num)
            if opt_cols["pdb_id"]
            else (prot_obj.pdb_id if prot_obj else None)
        )

        rows_to_insert.append(
            DockingResult(
                compound_id=comp_obj.id if comp_obj else None,
                protein_id=prot_obj.id if prot_obj else None,
                compound_name=comp_obj.name if comp_obj else comp_name,
                target_gene=prot_obj.gene_symbol if prot_obj else gene.upper(),
                target_protein=target_protein,
                pdb_id=pdb_id,
                docking_software=(
                    _parse_str(row[opt_cols["docking_software"]], "docking_software", row_num)
                    if opt_cols["docking_software"]
                    else None
                )
                or "AutoDock 4.2.6",
                binding_energy=energy,
                rmsd=_parse_float(row[opt_cols["rmsd"]], "rmsd", row_num) if opt_cols["rmsd"] else None,
                rmsd_lb=_parse_float(row[opt_cols["rmsd_lb"]], "rmsd_lb", row_num) if opt_cols["rmsd_lb"] else None,
                rmsd_ub=_parse_float(row[opt_cols["rmsd_ub"]], "rmsd_ub", row_num) if opt_cols["rmsd_ub"] else None,
                inhibition_constant_ki=_parse_str(row[opt_cols["ki"]], "inhibition_constant_ki", row_num)
                if opt_cols["ki"]
                else None,
                hydrogen_bonds=_parse_str(row[opt_cols["hydrogen_bonds"]], "hydrogen_bonds", row_num)
                if opt_cols["hydrogen_bonds"]
                else None,
                hydrogen_bond_count=_parse_int(row[opt_cols["hydrogen_bond_count"]], "hydrogen_bond_count", row_num)
                if opt_cols["hydrogen_bond_count"]
                else None,
                interacting_residues=_parse_str(row[opt_cols["interacting_residues"]], "interacting_residues", row_num)
                if opt_cols["interacting_residues"]
                else None,
                interaction_details=_parse_str(row[opt_cols["interaction_details"]], "interaction_details", row_num)
                if opt_cols["interaction_details"]
                else None,
                grid_center=_parse_str(row[opt_cols["grid_center"]], "grid_center", row_num)
                if opt_cols["grid_center"]
                else None,
                grid_size=_parse_str(row[opt_cols["grid_size"]], "grid_size", row_num)
                if opt_cols["grid_size"]
                else None,
                run_number=_parse_int(row[opt_cols["run_number"]], "run_number", row_num)
                if opt_cols["run_number"]
                else None,
                status=row_status,
            )
        )

    stored_filename, stored_path = _save_original_file("docking", filename, raw_bytes)
    if replace_mode == "replace":
        db.query(DockingResult).delete()
    upload = _create_upload_record(
        db, "docking", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )
    for item in rows_to_insert:
        item.dataset_upload_id = upload.id
        db.add(item)
    upload.row_count = len(rows_to_insert)
    db.commit()
    db.refresh(upload)
    return upload, len(rows_to_insert), warnings[:20]


def import_ppi_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "STRING PPI Import",
    replace_mode: str = "replace",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    file_format = _detect_format(filename)
    rows_to_insert: List[ProteinInteraction] = []

    if file_format == "json":
        try:
            payload = json.loads(raw_bytes.decode("utf-8"))
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON file: {exc}") from exc

        edges = payload.get("edges") or payload.get("links") if isinstance(payload, dict) else payload
        if not isinstance(edges, list) or len(edges) == 0:
            raise HTTPException(
                status_code=400,
                detail="JSON PPI file must be a list of edges or an object containing an 'edges' or 'links' array.",
            )
        for idx, edge in enumerate(edges, start=1):
            if not isinstance(edge, dict):
                raise HTTPException(status_code=400, detail=f"Edge #{idx} must be a JSON object.")
            pa = _parse_str(
                edge.get("protein_a") or edge.get("source") or edge.get("node1"), "protein_a", idx, required=True
            )
            pb = _parse_str(
                edge.get("protein_b") or edge.get("target") or edge.get("node2"), "protein_b", idx, required=True
            )
            score = _parse_float(
                edge.get("combined_score") or edge.get("score") or edge.get("weight"), "combined_score", idx
            )
            rows_to_insert.append(
                ProteinInteraction(
                    protein_a=pa.upper(),
                    protein_b=pb.upper(),
                    combined_score=score,
                    experimental_score=_parse_float(edge.get("experimental_score"), "experimental_score", idx),
                    database_score=_parse_float(edge.get("database_score"), "database_score", idx),
                    textmining_score=_parse_float(edge.get("textmining_score"), "textmining_score", idx),
                    coexpression_score=_parse_float(edge.get("coexpression_score"), "coexpression_score", idx),
                    interaction_source=str(edge.get("interaction_source") or source or "STRING"),
                )
            )
    else:
        df = _read_tabular(raw_bytes, file_format)
        req_map = _require_columns(
            df,
            {
                "protein_a": ["protein_a", "node1", "protein1", "source", "preferred_name_a", "preferredname_a"],
                "protein_b": ["protein_b", "node2", "protein2", "target", "preferred_name_b", "preferredname_b"],
            },
        )
        opt_cols = {
            "combined_score": _resolve_column(df, ["combined_score", "score", "weight"]),
            "experimental_score": _resolve_column(
                df, ["experimental_score", "experimentally_determined_interaction", "experimental", "escore"]
            ),
            "database_score": _resolve_column(df, ["database_score", "database_annotated", "database", "dscore"]),
            "textmining_score": _resolve_column(df, ["textmining_score", "textmining", "tscore"]),
            "coexpression_score": _resolve_column(df, ["coexpression_score", "coexpression", "ascore"]),
            "interaction_source": _resolve_column(df, ["interaction_source", "source_db"]),
        }
        for idx, row in df.iterrows():
            row_num = int(idx) + 2
            pa = _parse_str(row[req_map["protein_a"]], "protein_a", row_num, required=True)
            pb = _parse_str(row[req_map["protein_b"]], "protein_b", row_num, required=True)
            rows_to_insert.append(
                ProteinInteraction(
                    protein_a=pa.upper(),
                    protein_b=pb.upper(),
                    combined_score=_parse_float(row[opt_cols["combined_score"]], "combined_score", row_num)
                    if opt_cols["combined_score"]
                    else None,
                    experimental_score=_parse_float(
                        row[opt_cols["experimental_score"]], "experimental_score", row_num
                    )
                    if opt_cols["experimental_score"]
                    else None,
                    database_score=_parse_float(row[opt_cols["database_score"]], "database_score", row_num)
                    if opt_cols["database_score"]
                    else None,
                    textmining_score=_parse_float(row[opt_cols["textmining_score"]], "textmining_score", row_num)
                    if opt_cols["textmining_score"]
                    else None,
                    coexpression_score=_parse_float(
                        row[opt_cols["coexpression_score"]], "coexpression_score", row_num
                    )
                    if opt_cols["coexpression_score"]
                    else None,
                    interaction_source=(
                        _parse_str(row[opt_cols["interaction_source"]], "interaction_source", row_num)
                        if opt_cols["interaction_source"]
                        else None
                    )
                    or (source or "STRING"),
                )
            )

    stored_filename, stored_path = _save_original_file("ppi", filename, raw_bytes)
    if replace_mode == "replace":
        db.query(ProteinInteraction).delete()
    upload = _create_upload_record(
        db, "ppi", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )
    for item in rows_to_insert:
        item.dataset_upload_id = upload.id
        db.add(item)
    upload.row_count = len(rows_to_insert)
    db.commit()
    db.refresh(upload)
    return upload, len(rows_to_insert), []


def import_hub_genes_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "Cytoscape cytoHubba Import",
    replace_mode: str = "replace",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    file_format = _detect_format(filename)
    if file_format == "json":
        raise HTTPException(status_code=400, detail="Hub gene imports require a CSV or TSV file.")
    df = _read_tabular(raw_bytes, file_format)
    req_map = _require_columns(
        df,
        {
            "gene_symbol": ["gene_symbol", "name", "node", "gene", "symbol"],
            "ranking": ["ranking", "rank"],
            "centrality_score": ["centrality_score", "score", "mcc", "value"],
        },
    )
    opt_cols = {
        "protein_name": _resolve_column(df, ["protein_name", "description"]),
        "algorithm": _resolve_column(df, ["algorithm", "method"]),
        "degree": _resolve_column(df, ["degree"]),
        "betweenness": _resolve_column(df, ["betweenness", "betweenness_centrality"]),
        "closeness": _resolve_column(df, ["closeness", "closeness_centrality"]),
        "mcc_score": _resolve_column(df, ["mcc_score", "mcc"]),
    }

    proteins_by_gene = {p.gene_symbol.upper(): p for p in db.query(Protein).all()}
    rows_to_insert: List[HubGene] = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        gene = _parse_str(row[req_map["gene_symbol"]], "gene_symbol", row_num, required=True).upper()
        ranking = _parse_int(row[req_map["ranking"]], "ranking", row_num, required=True)
        score = _parse_float(row[req_map["centrality_score"]], "centrality_score", row_num, required=True)
        prot = proteins_by_gene.get(gene)
        rows_to_insert.append(
            HubGene(
                gene_symbol=gene,
                protein_name=(
                    _parse_str(row[opt_cols["protein_name"]], "protein_name", row_num)
                    if opt_cols["protein_name"]
                    else (prot.protein_name if prot else None)
                ),
                ranking=ranking,
                centrality_score=score,
                algorithm=(
                    _parse_str(row[opt_cols["algorithm"]], "algorithm", row_num)
                    if opt_cols["algorithm"]
                    else None
                )
                or "MCC",
                degree=_parse_float(row[opt_cols["degree"]], "degree", row_num) if opt_cols["degree"] else None,
                betweenness=_parse_float(row[opt_cols["betweenness"]], "betweenness", row_num)
                if opt_cols["betweenness"]
                else None,
                closeness=_parse_float(row[opt_cols["closeness"]], "closeness", row_num)
                if opt_cols["closeness"]
                else None,
                mcc_score=_parse_float(row[opt_cols["mcc_score"]], "mcc_score", row_num)
                if opt_cols["mcc_score"]
                else None,
            )
        )

    stored_filename, stored_path = _save_original_file("hub_genes", filename, raw_bytes)
    if replace_mode == "replace":
        db.query(HubGene).delete()
    upload = _create_upload_record(
        db, "hub_genes", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )
    for item in rows_to_insert:
        item.dataset_upload_id = upload.id
        db.add(item)
    upload.row_count = len(rows_to_insert)
    db.commit()
    db.refresh(upload)
    return upload, len(rows_to_insert), []


def import_go_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "GO Enrichment Import",
    replace_mode: str = "replace",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    file_format = _detect_format(filename)
    if file_format == "json":
        raise HTTPException(status_code=400, detail="GO enrichment imports require a CSV or TSV file.")
    df = _read_tabular(raw_bytes, file_format)
    req_map = _require_columns(
        df,
        {
            "category": ["category", "ontology", "aspect", "domain"],
            "term_id": ["term_id", "go_id", "id"],
            "term_name": ["term_name", "term", "description", "name"],
            "gene_count": ["gene_count", "count"],
            "p_value": ["p_value", "pvalue", "p_val"],
        },
    )
    opt_cols = {
        "fdr": _resolve_column(df, ["fdr", "p_adjust", "padj", "qvalue", "adj_p_value", "benjamini"]),
        "fold_enrichment": _resolve_column(df, ["fold_enrichment", "enrichment"]),
        "genes": _resolve_column(df, ["genes", "gene_id", "gene_list"]),
        "gene_ratio": _resolve_column(df, ["gene_ratio", "generatio"]),
        "background_ratio": _resolve_column(df, ["background_ratio", "bgratio", "bg_ratio"]),
    }

    rows_to_insert: List[GOResult] = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        raw_cat = _parse_str(row[req_map["category"]], "category", row_num, required=True)
        category = _normalize_go_category(raw_cat, row_num)
        term_id = _parse_str(row[req_map["term_id"]], "term_id", row_num, required=True)
        term_name = _parse_str(row[req_map["term_name"]], "term_name", row_num, required=True)
        gene_count = _parse_int(row[req_map["gene_count"]], "gene_count", row_num, required=True)
        p_value = _parse_float(row[req_map["p_value"]], "p_value", row_num, required=True)
        fdr = _parse_float(row[opt_cols["fdr"]], "fdr", row_num) if opt_cols["fdr"] else None
        sig_metric = fdr if fdr is not None else p_value
        rows_to_insert.append(
            GOResult(
                category=category,
                term_id=term_id,
                term_name=term_name,
                gene_count=gene_count,
                gene_ratio=_parse_str(row[opt_cols["gene_ratio"]], "gene_ratio", row_num) if opt_cols["gene_ratio"] else None,
                background_ratio=_parse_str(row[opt_cols["background_ratio"]], "background_ratio", row_num)
                if opt_cols["background_ratio"]
                else None,
                p_value=p_value,
                fdr=fdr,
                fold_enrichment=_parse_float(row[opt_cols["fold_enrichment"]], "fold_enrichment", row_num)
                if opt_cols["fold_enrichment"]
                else None,
                genes=_parse_str(row[opt_cols["genes"]], "genes", row_num) if opt_cols["genes"] else None,
                is_significant=bool(sig_metric < 0.05),
                source=source or "Imported",
            )
        )

    stored_filename, stored_path = _save_original_file("go", filename, raw_bytes)
    if replace_mode == "replace":
        db.query(GOResult).delete()
    upload = _create_upload_record(
        db, "go", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )
    for item in rows_to_insert:
        item.dataset_upload_id = upload.id
        db.add(item)
    upload.row_count = len(rows_to_insert)
    db.commit()
    db.refresh(upload)
    return upload, len(rows_to_insert), []


def import_kegg_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "KEGG Enrichment Import",
    replace_mode: str = "replace",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    file_format = _detect_format(filename)
    if file_format == "json":
        raise HTTPException(status_code=400, detail="KEGG enrichment imports require a CSV or TSV file.")
    df = _read_tabular(raw_bytes, file_format)
    req_map = _require_columns(
        df,
        {
            "pathway_id": ["pathway_id", "kegg_id", "id"],
            "pathway_name": ["pathway_name", "term", "description", "pathway", "name"],
            "gene_count": ["gene_count", "count"],
            "p_value": ["p_value", "pvalue", "p_val"],
        },
    )
    opt_cols = {
        "category": _resolve_column(df, ["category", "pathway_category"]),
        "fdr": _resolve_column(df, ["fdr", "p_adjust", "padj", "qvalue", "adj_p_value", "benjamini"]),
        "fold_enrichment": _resolve_column(df, ["fold_enrichment", "enrichment"]),
        "genes": _resolve_column(df, ["genes", "gene_id", "gene_list"]),
        "gene_ratio": _resolve_column(df, ["gene_ratio", "generatio"]),
        "background_ratio": _resolve_column(df, ["background_ratio", "bgratio", "bg_ratio"]),
    }

    rows_to_insert: List[KEGGResult] = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        pathway_id = _parse_str(row[req_map["pathway_id"]], "pathway_id", row_num, required=True)
        pathway_name = _parse_str(row[req_map["pathway_name"]], "pathway_name", row_num, required=True)
        gene_count = _parse_int(row[req_map["gene_count"]], "gene_count", row_num, required=True)
        p_value = _parse_float(row[req_map["p_value"]], "p_value", row_num, required=True)
        fdr = _parse_float(row[opt_cols["fdr"]], "fdr", row_num) if opt_cols["fdr"] else None
        sig_metric = fdr if fdr is not None else p_value
        rows_to_insert.append(
            KEGGResult(
                pathway_id=pathway_id,
                pathway_name=pathway_name,
                category=_parse_str(row[opt_cols["category"]], "category", row_num) if opt_cols["category"] else None,
                gene_count=gene_count,
                gene_ratio=_parse_str(row[opt_cols["gene_ratio"]], "gene_ratio", row_num) if opt_cols["gene_ratio"] else None,
                background_ratio=_parse_str(row[opt_cols["background_ratio"]], "background_ratio", row_num)
                if opt_cols["background_ratio"]
                else None,
                p_value=p_value,
                fdr=fdr,
                fold_enrichment=_parse_float(row[opt_cols["fold_enrichment"]], "fold_enrichment", row_num)
                if opt_cols["fold_enrichment"]
                else None,
                genes=_parse_str(row[opt_cols["genes"]], "genes", row_num) if opt_cols["genes"] else None,
                is_significant=bool(sig_metric < 0.05),
                source=source or "Imported",
            )
        )

    stored_filename, stored_path = _save_original_file("kegg", filename, raw_bytes)
    if replace_mode == "replace":
        db.query(KEGGResult).delete()
    upload = _create_upload_record(
        db, "kegg", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )
    for item in rows_to_insert:
        item.dataset_upload_id = upload.id
        db.add(item)
    upload.row_count = len(rows_to_insert)
    db.commit()
    db.refresh(upload)
    return upload, len(rows_to_insert), []


CONCENTRATION_ACTIVITY_TYPES = {
    "IC50",
    "Ki",
    "Kd",
    "EC50",
    "AC50",
    "GI50",
    "LC50",
    "ED50",
    "Km",
}

ACTIVITY_TYPE_ALIASES = {
    "ic50": "IC50",
    "ic_50": "IC50",
    "ic-50": "IC50",
    "ic 50": "IC50",
    "ki": "Ki",
    "k_i": "Ki",
    "k-i": "Ki",
    "kd": "Kd",
    "k_d": "Kd",
    "k-d": "Kd",
    "ec50": "EC50",
    "ec_50": "EC50",
    "ec-50": "EC50",
    "ec 50": "EC50",
    "ac50": "AC50",
    "ac_50": "AC50",
    "ac-50": "AC50",
    "gi50": "GI50",
    "gi_50": "GI50",
    "gi-50": "GI50",
    "lc50": "LC50",
    "lc_50": "LC50",
    "lc-50": "LC50",
    "ed50": "ED50",
    "ed_50": "ED50",
    "ed-50": "ED50",
    "km": "Km",
    "k_m": "Km",
    "pic50": "pIC50",
    "pki": "pKi",
    "pkd": "pKd",
    "pec50": "pEC50",
    "pchembl": "pChEMBL",
    "pchembl_value": "pChEMBL",
}


def _normalize_activity_type(val: Any, row_num: int) -> Optional[str]:
    text = _parse_str(val, "activity_type", row_num)
    if text is None:
        return None
    canonical = ACTIVITY_TYPE_ALIASES.get(text.strip().lower())
    return canonical if canonical is not None else text.strip()


def _parse_activity_value(val: Any, row_num: int) -> Optional[float]:
    text = str(val).strip() if val is not None else ""
    if text == "" or text.lower() in {"na", "nan", "null", "none", "-"}:
        return None
    if any(ch in text for ch in ("<", ">", "~", "≈")) or text.startswith("="):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Row {row_num}: censored or qualifier-prefixed activity measurement '{text}' "
                "for 'activity_value' is not supported. Supply an exact uncensored numeric value "
                "without qualifiers such as '>' or '<'."
            ),
        )
    try:
        parsed = float(text)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Row {row_num}: invalid numeric value '{text}' for 'activity_value'.",
        ) from exc
    if not math.isfinite(parsed):
        raise HTTPException(
            status_code=400,
            detail=f"Row {row_num}: non-finite numeric value '{text}' for 'activity_value'.",
        )
    return parsed


def _normalize_activity_units(val: Any, row_num: int) -> Optional[str]:
    text = _parse_str(val, "activity_units", row_num)
    if text is None:
        return None
    normalized = text.replace("\u00b5", "u").replace("\u03bc", "u").strip()
    low = normalized.lower()
    if low in {"um", "umol/l", "micromolar"}:
        return "uM"
    if low in {"nm", "nmol/l", "nanomolar"}:
        return "nM"
    if low in {"pm", "pmol/l", "picomolar"}:
        return "pM"
    if low in {"fm", "fmol/l", "femtomolar"}:
        return "fM"
    if normalized == "mM" or low in {"mmol/l", "millimolar"}:
        return "mM"
    if normalized == "M" or low in {"mol/l", "molar"}:
        return "M"
    if low == "ug/ml":
        return "ug/mL"
    if low == "ug/l":
        return "ug/L"
    if low == "mg/ml":
        return "mg/mL"
    if low == "ng/ml":
        return "ng/mL"
    if low == "pg/ml":
        return "pg/mL"
    return normalized


def _parse_pmid(val: Any, row_num: int) -> Optional[str]:
    text = _parse_str(val, "pmid", row_num)
    if text is None:
        return None
    cleaned = re.sub(r"^pmid\s*:\s*", "", text, flags=re.IGNORECASE).strip()
    return cleaned or None


def _compound_target_dedup_key(item: CompoundTarget) -> Tuple[Any, ...]:
    """Canonical identity key for exact duplicate detection across append imports.

    Distinct endpoints (IC50 vs Ki vs Kd vs EC50), assays, PMIDs, source_record_ids,
    and evidence sources intentionally remain distinct keys and are never merged.
    """
    return (
        (item.compound_name or "").strip().lower(),
        (item.gene_symbol or "").strip().upper(),
        (item.interaction_type or "").strip().lower(),
        item.confidence_score,
        (item.evidence_source or "").strip().lower(),
        (item.activity_type or "").strip(),
        item.activity_value,
        (item.activity_units or "").strip(),
        (item.assay_id or "").strip(),
        (item.pmid or "").strip(),
        (item.source_record_id or "").strip(),
    )


def import_compound_target_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "Compound-Target Import",
    replace_mode: str = "replace",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    file_format = _detect_format(filename)
    if file_format == "json":
        raise HTTPException(status_code=400, detail="Compound-target imports require a CSV or TSV file.")
    df = _read_tabular(raw_bytes, file_format)
    req_map = _require_columns(
        df,
        {
            "compound_name": ["compound_name", "compound", "ligand"],
            "gene_symbol": ["gene_symbol", "target", "protein", "gene"],
        },
    )
    opt_cols = {
        "interaction_type": _resolve_column(df, ["interaction_type", "mechanism", "type"]),
        "confidence_score": _resolve_column(df, ["confidence_score", "score", "probability"]),
        "activity_type": _resolve_column(
            df, ["activity_type", "standard_type", "endpoint", "measurement_type"]
        ),
        "activity_value": _resolve_column(
            df, ["activity_value", "standard_value", "experimental_value"]
        ),
        "activity_units": _resolve_column(df, ["activity_units", "standard_units", "units", "unit"]),
        "assay_id": _resolve_column(df, ["assay_id", "assay_chembl_id", "bindingdb_assay_id", "aid"]),
        "pmid": _resolve_column(df, ["pmid", "pubmed_id", "pubmed", "reference_pmid"]),
        "source_record_id": _resolve_column(
            df,
            ["source_record_id", "record_id", "activity_id", "chembl_activity_id", "reactant_set_id"],
        ),
        "evidence_source": _resolve_column(df, ["evidence_source", "source"]),
    }

    compounds_by_name = {c.name.lower(): c for c in db.query(Compound).all()}
    proteins_by_gene = {p.gene_symbol.upper(): p for p in db.query(Protein).all()}
    rows_to_insert: List[CompoundTarget] = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        comp_name = _parse_str(row[req_map["compound_name"]], "compound_name", row_num, required=True)
        gene = _parse_str(row[req_map["gene_symbol"]], "gene_symbol", row_num, required=True).upper()
        comp = compounds_by_name.get(comp_name.lower())
        prot = proteins_by_gene.get(gene)

        activity_type = (
            _normalize_activity_type(row[opt_cols["activity_type"]], row_num)
            if opt_cols["activity_type"]
            else None
        )
        activity_value = (
            _parse_activity_value(row[opt_cols["activity_value"]], row_num)
            if opt_cols["activity_value"]
            else None
        )
        activity_units = (
            _normalize_activity_units(row[opt_cols["activity_units"]], row_num)
            if opt_cols["activity_units"]
            else None
        )

        if activity_value is not None:
            if activity_type is None:
                raise HTTPException(
                    status_code=400,
                    detail=f"Row {row_num}: 'activity_type' (e.g., IC50, Ki, Kd, EC50) is required when 'activity_value' is provided.",
                )
            if activity_type in CONCENTRATION_ACTIVITY_TYPES:
                if activity_units is None:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Row {row_num}: 'activity_units' (e.g., nM, uM) is required for concentration-based endpoint '{activity_type}'.",
                    )
                if activity_value <= 0:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Row {row_num}: concentration-based endpoint '{activity_type}' requires a positive 'activity_value' (got {activity_value}).",
                    )

        rows_to_insert.append(
            CompoundTarget(
                compound_id=comp.id if comp else None,
                protein_id=prot.id if prot else None,
                compound_name=comp.name if comp else comp_name,
                gene_symbol=prot.gene_symbol if prot else gene,
                interaction_type=_parse_str(row[opt_cols["interaction_type"]], "interaction_type", row_num)
                if opt_cols["interaction_type"]
                else None,
                confidence_score=_parse_float(row[opt_cols["confidence_score"]], "confidence_score", row_num)
                if opt_cols["confidence_score"]
                else None,
                activity_type=activity_type,
                activity_value=activity_value,
                activity_units=activity_units,
                assay_id=_parse_str(row[opt_cols["assay_id"]], "assay_id", row_num)
                if opt_cols["assay_id"]
                else None,
                pmid=_parse_pmid(row[opt_cols["pmid"]], row_num) if opt_cols["pmid"] else None,
                source_record_id=_parse_str(row[opt_cols["source_record_id"]], "source_record_id", row_num)
                if opt_cols["source_record_id"]
                else None,
                evidence_source=(
                    _parse_str(row[opt_cols["evidence_source"]], "evidence_source", row_num)
                    if opt_cols["evidence_source"]
                    else None
                )
                or source,
            )
        )

    warnings: List[str] = []
    rows_final: List[CompoundTarget] = rows_to_insert

    if replace_mode == "replace":
        db.query(CompoundTarget).delete(synchronize_session=False)
    elif replace_mode == "replace_uploaded":
        matched_ids = {item.compound_id for item in rows_to_insert if item.compound_id is not None}
        uploaded_names = {item.compound_name.strip().lower() for item in rows_to_insert if item.compound_name}
        filters = []
        if matched_ids:
            filters.append(CompoundTarget.compound_id.in_(matched_ids))
        if uploaded_names:
            filters.append(func.lower(CompoundTarget.compound_name).in_(uploaded_names))
        if filters:
            removed = db.query(CompoundTarget).filter(or_(*filters)).delete(synchronize_session=False)
            if removed:
                warnings.append(
                    f"Replaced {removed} existing association(s) for {len(uploaded_names)} uploaded compound(s); other compounds preserved."
                )
    elif replace_mode == "append":
        existing_keys = {_compound_target_dedup_key(existing) for existing in db.query(CompoundTarget).all()}
        deduped_rows: List[CompoundTarget] = []
        skipped_duplicates = 0
        for item in rows_to_insert:
            key = _compound_target_dedup_key(item)
            if key in existing_keys:
                skipped_duplicates += 1
                continue
            existing_keys.add(key)
            deduped_rows.append(item)
        rows_final = deduped_rows
        if skipped_duplicates:
            warnings.append(
                f"Skipped {skipped_duplicates} exact duplicate record(s) during append while preserving existing rows and distinct assays."
            )

    stored_filename, stored_path = _save_original_file("compound_targets", filename, raw_bytes)
    upload = _create_upload_record(
        db, "compound_targets", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )
    for item in rows_final:
        item.dataset_upload_id = upload.id
        db.add(item)
    upload.row_count = len(rows_final)
    db.commit()
    db.refresh(upload)
    return upload, len(rows_final), warnings[:20]


def import_gene_disease_dataset(
    db: Session,
    filename: str,
    raw_bytes: bytes,
    source: str = "Open Targets / DisGeNET Import",
    replace_mode: str = "append",
    notes: Optional[str] = None,
) -> Tuple[DatasetUpload, int, List[str]]:
    """Import Open Targets or DisGeNET IVDD gene-disease association datasets."""
    file_format = _detect_format(filename)
    if file_format == "json":
        raise HTTPException(status_code=400, detail="Gene-disease imports require a CSV or TSV file.")
    df = _read_tabular(raw_bytes, file_format)
    req_map = _require_columns(
        df,
        {
            "gene_symbol": ["gene_symbol", "target_approvedsymbol", "genesymbol", "symbol", "gene"],
        },
    )
    opt_cols = {
        "protein_name": _resolve_column(df, ["protein_name", "target_approvedname", "genename", "gene_full_name", "name"]),
        "ensembl_id": _resolve_column(df, ["ensembl_id", "targetid", "ensembl"]),
        "uniprot_id": _resolve_column(df, ["uniprot_id", "uniprot"]),
        "pdb_id": _resolve_column(df, ["pdb_id", "pdb"]),
        "score": _resolve_column(df, ["ivdd_association_score", "association_score", "globalscore", "score"]),
        "evidence_source": _resolve_column(df, ["evidence_source", "datasourceid", "source"]),
        "functional_category": _resolve_column(df, ["functional_category", "category"]),
        "description": _resolve_column(df, ["description"]),
    }

    stored_filename, stored_path = _save_original_file("gene_disease", filename, raw_bytes)
    upload = _create_upload_record(
        db, "gene_disease", filename, stored_filename, stored_path, file_format, source, replace_mode, notes
    )

    updated_or_added = 0
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        gene = _parse_str(row[req_map["gene_symbol"]], "gene_symbol", row_num, required=True).upper()
        prot = db.query(Protein).filter(Protein.gene_symbol == gene).first()

        score = _parse_float(row[opt_cols["score"]], "score", row_num) if opt_cols["score"] else None
        ev_source = (
            _parse_str(row[opt_cols["evidence_source"]], "evidence_source", row_num)
            if opt_cols["evidence_source"]
            else None
        ) or source
        pname = (
            _parse_str(row[opt_cols["protein_name"]], "protein_name", row_num)
            if opt_cols["protein_name"]
            else None
        )
        ensembl = (
            _parse_str(row[opt_cols["ensembl_id"]], "ensembl_id", row_num) if opt_cols["ensembl_id"] else None
        )
        uniprot = (
            _parse_str(row[opt_cols["uniprot_id"]], "uniprot_id", row_num) if opt_cols["uniprot_id"] else None
        )
        pdb_id = _parse_str(row[opt_cols["pdb_id"]], "pdb_id", row_num) if opt_cols["pdb_id"] else None
        cat = (
            _parse_str(row[opt_cols["functional_category"]], "functional_category", row_num)
            if opt_cols["functional_category"]
            else None
        )
        desc = _parse_str(row[opt_cols["description"]], "description", row_num) if opt_cols["description"] else None

        if prot is None:
            prot = Protein(
                gene_symbol=gene,
                protein_name=pname or gene,
                ensembl_id=ensembl,
                uniprot_id=uniprot,
                pdb_id=pdb_id,
                ivdd_association_score=score,
                evidence_source=ev_source,
                functional_category=cat or "Imported IVDD Association",
                description=desc,
                organism="Homo sapiens",
                data_origin="imported",
            )
            db.add(prot)
        else:
            if score is not None:
                prot.ivdd_association_score = score
            if ev_source:
                prot.evidence_source = ev_source
            if ensembl:
                prot.ensembl_id = ensembl
            if uniprot:
                prot.uniprot_id = uniprot
            if pdb_id:
                prot.pdb_id = pdb_id
            if cat:
                prot.functional_category = cat
            if desc:
                prot.description = desc
        updated_or_added += 1

    upload.row_count = updated_or_added
    db.commit()
    db.refresh(upload)
    return upload, updated_or_added, []
