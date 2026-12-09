"""Read-only Stage 3 validation tool for DiscDockNet compound-target curation files.

Checks any curated CSV/TSV dataset against the canonical 5 nutraceuticals,
14 human IVDD protein targets, and Stage 1/2 importer integrity rules without
modifying any database records or source datasets.
"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from services.import_service import (  # noqa: E402
    CONCENTRATION_ACTIVITY_TYPES,
    _normalize_activity_type,
    _normalize_activity_units,
    _normalize_col,
    _parse_pmid,
)

COMPOUNDS_CSV = PROJECT_ROOT / "datasets" / "processed" / "compounds.csv"
PROTEINS_CSV = PROJECT_ROOT / "datasets" / "processed" / "proteins.csv"
DEFAULT_TARGET = Path(__file__).resolve().parent / "compound_target_import_template.csv"
DEFAULT_REPORT = Path(__file__).resolve().parent / "compound_target_validation_report.md"

MISSING_TOKENS = {"", "na", "nan", "null", "none", "-"}
SUPPORTED_CONCENTRATION_UNITS = {"nM", "uM", "pM", "fM", "mM", "M"}


def load_reference_sets() -> Tuple[Dict[str, Dict[str, str]], Dict[str, Dict[str, str]]]:
    """Load canonical compounds and IVDD target proteins from reference CSVs."""
    compounds: Dict[str, Dict[str, str]] = {}
    with COMPOUNDS_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            name = (row.get("name") or "").strip()
            if name:
                compounds[name.lower()] = row

    proteins: Dict[str, Dict[str, str]] = {}
    with PROTEINS_CSV.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            gene = (row.get("gene_symbol") or "").strip().upper()
            if gene:
                proteins[gene] = row

    return compounds, proteins


def _clean_text(val: Optional[str]) -> Optional[str]:
    text = (val or "").strip()
    if text.lower() in MISSING_TOKENS:
        return None
    return text


def _decode_file(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode {path} as UTF-8 or Windows-1252.")


def validate_dataset(target_path: Path) -> Dict[str, Any]:
    """Validate a curated compound-target CSV/TSV file and categorize findings."""
    ref_compounds, ref_proteins = load_reference_sets()
    text = _decode_file(target_path)
    delimiter = "\t" if target_path.suffix.lower() in {".tsv", ".tab", ".txt"} else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)

    raw_headers = reader.fieldnames or []
    col_lookup: Dict[str, str] = {}
    for hdr in raw_headers:
        norm = _normalize_col(str(hdr))
        if norm and norm not in col_lookup:
            col_lookup[norm] = hdr

    def pick(row: Dict[str, str], aliases: List[str]) -> Optional[str]:
        for alias in aliases:
            orig = col_lookup.get(alias)
            if orig is not None:
                return row.get(orig)
        return None

    missing_required_columns: List[str] = []
    if not any(a in col_lookup for a in ("compound_name", "compound", "ligand")):
        missing_required_columns.append("compound_name (or compound / ligand)")
    if not any(a in col_lookup for a in ("gene_symbol", "target", "protein", "gene")):
        missing_required_columns.append("gene_symbol (or target / protein / gene)")

    missing_identifiers: List[str] = []
    duplicate_records: List[str] = []
    unsupported_activities: List[str] = []
    warnings: List[str] = []

    exact_seen: Dict[Tuple[Any, ...], int] = {}
    assay_context_seen: Dict[Tuple[str, str, str, str, str], int] = {}
    rows_inspected = 0
    experimental_rows = 0
    computational_rows = 0

    for row_num, row in enumerate(reader, start=2):
        rows_inspected += 1
        comp_raw = _clean_text(pick(row, ["compound_name", "compound", "ligand"]))
        gene_raw = _clean_text(pick(row, ["gene_symbol", "target", "protein", "gene"]))
        interaction_type = _clean_text(pick(row, ["interaction_type", "mechanism", "type"]))
        conf_raw = _clean_text(pick(row, ["confidence_score", "score", "probability"]))
        ev_source = _clean_text(pick(row, ["evidence_source", "source", "source_database"]))
        act_type_raw = pick(row, ["activity_type", "standard_type", "endpoint", "measurement_type"])
        act_val_raw = pick(row, ["activity_value", "standard_value", "experimental_value"])
        act_units_raw = pick(row, ["activity_units", "standard_units", "units", "unit"])
        act_rel_raw = _clean_text(pick(row, ["activity_relation"]))
        assay_id = _clean_text(pick(row, ["assay_id", "assay_chembl_id", "bindingdb_assay_id", "aid"]))
        pmid = _parse_pmid(pick(row, ["pmid", "pubmed_id", "pubmed", "reference_pmid"]), row_num)
        source_record_id = _clean_text(
            pick(row, ["source_record_id", "record_id", "activity_id", "chembl_activity_id", "reactant_set_id"])
        )

        # 1. Identifier verification
        if not comp_raw:
            missing_identifiers.append(f"Row {row_num}: missing compound_name.")
        elif comp_raw.lower() not in ref_compounds:
            missing_identifiers.append(
                f"Row {row_num}: compound_name '{comp_raw}' does not match the 5 approved DiscDockNet compounds."
            )

        gene_norm = gene_raw.upper() if gene_raw else ""
        if not gene_norm:
            missing_identifiers.append(f"Row {row_num}: missing gene_symbol.")
        elif gene_norm not in ref_proteins:
            missing_identifiers.append(
                f"Row {row_num}: gene_symbol '{gene_raw}' does not match the 14 approved human IVDD target genes."
            )

        if not ev_source:
            missing_identifiers.append(f"Row {row_num}: missing evidence_source.")

        if pmid and not re.fullmatch(r"\d+", pmid):
            missing_identifiers.append(f"Row {row_num}: pmid '{pmid}' is not purely numeric.")

        # 2. Confidence score check
        conf_val: Optional[float] = None
        if conf_raw is not None:
            try:
                conf_val = float(conf_raw)
                if not math.isfinite(conf_val):
                    unsupported_activities.append(f"Row {row_num}: non-finite confidence_score '{conf_raw}'.")
            except ValueError:
                unsupported_activities.append(f"Row {row_num}: non-numeric confidence_score '{conf_raw}'.")

        # 3. Experimental activity & unit verification
        act_type = _normalize_activity_type(act_type_raw, row_num)
        act_units = _normalize_activity_units(act_units_raw, row_num)
        act_val_text = (act_val_raw or "").strip()
        act_val: Optional[float] = None

        if act_rel_raw and act_rel_raw != "=":
            unsupported_activities.append(
                f"Row {row_num}: worksheet activity_relation '{act_rel_raw}' indicates a censored/approximate readout; exclude before importing."
            )

        if act_val_text and act_val_text.lower() not in MISSING_TOKENS:
            if any(ch in act_val_text for ch in ("<", ">", "~", "≈")) or act_val_text.startswith("="):
                unsupported_activities.append(
                    f"Row {row_num}: censored/qualifier-prefixed activity_value '{act_val_text}' is rejected by importer."
                )
            else:
                try:
                    parsed = float(act_val_text)
                    if not math.isfinite(parsed):
                        unsupported_activities.append(f"Row {row_num}: non-finite activity_value '{act_val_text}'.")
                    else:
                        act_val = parsed
                except ValueError:
                    unsupported_activities.append(
                        f"Row {row_num}: non-numeric activity_value '{act_val_text}'."
                    )

        if act_val is not None:
            experimental_rows += 1
            if act_type is None:
                unsupported_activities.append(
                    f"Row {row_num}: missing activity_type when activity_value ({act_val}) is provided."
                )
            elif act_type in CONCENTRATION_ACTIVITY_TYPES:
                if act_units is None:
                    unsupported_activities.append(
                        f"Row {row_num}: missing activity_units for concentration endpoint '{act_type}'."
                    )
                elif act_units not in SUPPORTED_CONCENTRATION_UNITS:
                    warnings.append(
                        f"Row {row_num}: non-standard concentration unit '{act_units}' for endpoint '{act_type}'."
                    )
                if act_val <= 0:
                    unsupported_activities.append(
                        f"Row {row_num}: concentration endpoint '{act_type}' requires positive activity_value (got {act_val})."
                    )

            if not any((assay_id, pmid, source_record_id)):
                missing_identifiers.append(
                    f"Row {row_num}: experimental activity row lacks assay_id, pmid, and source_record_id provenance."
                )

            if conf_val is not None:
                warnings.append(
                    f"Row {row_num}: both confidence_score ({conf_val}) and experimental activity_value ({act_val}) are set; verify confidence_score is not duplicating activity."
                )
        elif conf_val is not None:
            computational_rows += 1

        # 4. Duplicate checks
        exact_key = (
            (comp_raw or "").lower(),
            gene_norm,
            (interaction_type or "").lower(),
            conf_val,
            (ev_source or "").lower(),
            act_type or "",
            act_val,
            act_units or "",
            assay_id or "",
            pmid or "",
            source_record_id or "",
        )
        if exact_key in exact_seen:
            duplicate_records.append(
                f"Row {row_num}: exact duplicate of Row {exact_seen[exact_key]} ({comp_raw} / {gene_norm})."
            )
        else:
            exact_seen[exact_key] = row_num

        if source_record_id or assay_id:
            ctx_key = (
                (comp_raw or "").lower(),
                gene_norm,
                (ev_source or "").lower(),
                act_type or "",
                assay_id or source_record_id or "",
            )
            if ctx_key in assay_context_seen and exact_key not in exact_seen:
                pass
            if ctx_key in assay_context_seen and assay_context_seen[ctx_key] != row_num:
                if exact_key in exact_seen and exact_seen[exact_key] == assay_context_seen[ctx_key]:
                    pass
                else:
                    warnings.append(
                        f"Row {row_num}: shares compound/gene/source/endpoint/assay context with Row {assay_context_seen[ctx_key]}; verify distinct source_record_id or check for near-duplicate."
                    )
            else:
                assay_context_seen[ctx_key] = row_num

    return {
        "target_file": str(target_path),
        "columns_found": list(raw_headers),
        "missing_required_columns": missing_required_columns,
        "rows_inspected": rows_inspected,
        "experimental_rows": experimental_rows,
        "computational_rows": computational_rows,
        "missing_identifiers": missing_identifiers,
        "duplicate_records": duplicate_records,
        "unsupported_activities": unsupported_activities,
        "warnings": warnings,
        "ref_compounds_count": len(ref_compounds),
        "ref_proteins_count": len(ref_proteins),
    }


def render_markdown_report(result: Dict[str, Any]) -> str:
    """Format validation findings as a concise Markdown report."""
    total_errors = (
        len(result["missing_required_columns"])
        + len(result["missing_identifiers"])
        + len(result["duplicate_records"])
        + len(result["unsupported_activities"])
    )
    status = (
        "TEMPLATE VERIFIED (0 data rows; awaiting authentic curation)"
        if result["rows_inspected"] == 0 and total_errors == 0
        else ("PASS (0 blocking errors)" if total_errors == 0 else f"ISSUES DETECTED ({total_errors} error(s))")
    )

    def bullet_section(items: List[str], empty_msg: str) -> str:
        if not items:
            return f"- {empty_msg}\n"
        return "".join(f"- {item}\n" for item in items)

    lines = [
        "# DiscDockNet Stage 3 — Compound-Target Validation Report",
        "",
        f"- **Validated File:** `{Path(result['target_file']).name}`",
        f"- **Status:** {status}",
        f"- **Reference Catalog Checked:** {result['ref_compounds_count']} compounds &times; {result['ref_proteins_count']} human IVDD target proteins",
        f"- **Columns Detected ({len(result['columns_found'])}):** `{', '.join(result['columns_found'])}`",
        f"- **Data Rows Inspected:** {result['rows_inspected']} (`{result['experimental_rows']}` experimental activity rows, `{result['computational_rows']}` computational-score rows)",
        "",
        "## 1. Required Schema Columns",
        bullet_section(result["missing_required_columns"], "All required importer columns (`compound_name`, `gene_symbol`) are present."),
        "## 2. Missing or Unmatched Identifiers",
        bullet_section(result["missing_identifiers"], "No missing or unmatched compound, gene, PMID, or provenance identifiers detected."),
        "## 3. Duplicate Records",
        bullet_section(result["duplicate_records"], "No exact duplicate records detected."),
        "## 4. Unsupported Activity Measurements",
        bullet_section(result["unsupported_activities"], "No unsupported, un-unitized, non-positive, or censored (`>`, `<`, `~`) activity measurements detected."),
        "## 5. Curation Warnings & Integrity Notes",
        bullet_section(result["warnings"], "No additional warnings."),
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate DiscDockNet Stage 3 compound-target curation CSV/TSV.")
    parser.add_argument("--input", type=Path, default=DEFAULT_TARGET, help="Path to CSV/TSV file to validate.")
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT, help="Output Markdown report path.")
    parser.add_argument("--no-write-report", action="store_true", help="Print summary without overwriting report.")
    args = parser.parse_args()

    result = validate_dataset(args.input)
    report_md = render_markdown_report(result)
    if not args.no_write_report:
        args.report.write_text(report_md, encoding="utf-8")
    print(report_md)

    has_errors = any(
        (
            result["missing_required_columns"],
            result["missing_identifiers"],
            result["duplicate_records"],
            result["unsupported_activities"],
        )
    )
    return 1 if has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
