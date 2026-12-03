"""API routes for Gene Ontology (Module 7) and KEGG Pathway (Module 8) Enrichment."""

from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models import GOResult, KEGGResult
from schemas import (
    GOResponseOut,
    KEGGResponseOut,
    ReferencePathwayInfo,
    UploadResponseOut,
)
from services.import_service import import_go_dataset, import_kegg_dataset

router = APIRouter(prefix="/api", tags=["Functional Enrichment"])

IVDD_REFERENCE_PATHWAYS: List[ReferencePathwayInfo] = [
    ReferencePathwayInfo(
        pathway_id="hsa04064",
        pathway_name="NF-kappa B signaling pathway",
        relevance_note="Reference IVDD pathway category (IKKβ/NF-κB inflammatory cascade). Statistical significance is evaluated only after enrichment upload.",
        status="Awaiting enrichment data",
    ),
    ReferencePathwayInfo(
        pathway_id="hsa04668",
        pathway_name="TNF signaling pathway",
        relevance_note="Reference IVDD pathway category (TNF-driven catabolism and cytokine signaling). Statistical significance is evaluated only after enrichment upload.",
        status="Awaiting enrichment data",
    ),
    ReferencePathwayInfo(
        pathway_id="hsa04657",
        pathway_name="IL-17 signaling pathway",
        relevance_note="Reference IVDD pathway category (immune-mediated MMP/chemokine induction). Statistical significance is evaluated only after enrichment upload.",
        status="Awaiting enrichment data",
    ),
    ReferencePathwayInfo(
        pathway_id="hsa04621",
        pathway_name="NOD-like receptor signaling pathway",
        relevance_note="Reference IVDD pathway category (NLRP3 inflammasome and IL-1β activation). Statistical significance is evaluated only after enrichment upload.",
        status="Awaiting enrichment data",
    ),
    ReferencePathwayInfo(
        pathway_id="hsa04620",
        pathway_name="Toll-like receptor signaling pathway",
        relevance_note="Reference IVDD pathway category (innate immune pattern-recognition signaling in disc cells). Statistical significance is evaluated only after enrichment upload.",
        status="Awaiting enrichment data",
    ),
]


@router.get("/go", response_model=GOResponseOut, summary="Retrieve Gene Ontology enrichment results (BP, MF, CC)")
def get_go_results(
    category: Optional[str] = Query(default=None, description="Filter by BP, MF, or CC"),
    db: Session = Depends(get_db),
):
    all_rows = db.query(GOResult).all()
    counts: Dict[str, int] = {"BP": 0, "MF": 0, "CC": 0}
    for r in all_rows:
        counts[r.category] = counts.get(r.category, 0) + 1

    if not all_rows:
        return GOResponseOut(
            has_data=False,
            status_message="Gene Ontology enrichment pending. Upload a GO enrichment CSV or TSV file (BP, MF, CC).",
            total_records=0,
            counts_by_category=counts,
            results=[],
        )

    query = db.query(GOResult)
    if category and category.strip().upper() in {"BP", "MF", "CC"}:
        query = query.filter(GOResult.category == category.strip().upper())
    rows = query.order_by(GOResult.p_value.asc()).all()
    sig_count = sum(1 for r in rows if r.is_significant)

    return GOResponseOut(
        has_data=True,
        status_message=f"{len(rows)} GO enrichment term(s) loaded ({sig_count} significant at FDR < 0.05).",
        total_records=len(rows),
        significant_count=sig_count,
        counts_by_category=counts,
        results=rows,
    )


@router.post("/go/upload", response_model=UploadResponseOut, summary="Upload GO enrichment CSV/TSV file")
async def upload_go_file(
    file: UploadFile = File(...),
    source: str = Form("GO Enrichment Import"),
    replace_mode: str = Form("replace"),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    upload, count, warnings = import_go_dataset(
        db=db,
        filename=file.filename or "go_results.csv",
        raw_bytes=raw_bytes,
        source=source,
        replace_mode=replace_mode,
        notes=notes,
    )
    return UploadResponseOut(
        message=f"Successfully imported {count} GO enrichment term(s) from '{upload.original_filename}'.",
        upload=upload,
        imported_rows=count,
        warnings=warnings,
    )


@router.get("/kegg", response_model=KEGGResponseOut, summary="Retrieve KEGG pathway enrichment results")
def get_kegg_results(
    significant_only: bool = Query(default=False, description="Filter to statistically significant pathways (p/FDR < 0.05)"),
    db: Session = Depends(get_db),
):
    all_rows = db.query(KEGGResult).order_by(KEGGResult.p_value.asc()).all()
    sig_count = sum(1 for r in all_rows if r.is_significant)

    if not all_rows:
        return KEGGResponseOut(
            has_data=False,
            status_message=(
                "KEGG enrichment analysis pending. Reference pathway categories are shown for study context only; "
                "no statistical significance is claimed until enrichment results are imported."
            ),
            total_records=0,
            significant_count=0,
            results=[],
            reference_categories=IVDD_REFERENCE_PATHWAYS,
        )

    filtered = [r for r in all_rows if (not significant_only or r.is_significant)]
    return KEGGResponseOut(
        has_data=True,
        status_message=f"{len(filtered)} KEGG pathway(s) loaded ({sig_count} significant at threshold < 0.05).",
        total_records=len(filtered),
        significant_count=sig_count,
        results=filtered,
        reference_categories=IVDD_REFERENCE_PATHWAYS,
    )


@router.post("/kegg/upload", response_model=UploadResponseOut, summary="Upload KEGG enrichment CSV/TSV file")
async def upload_kegg_file(
    file: UploadFile = File(...),
    source: str = Form("KEGG Enrichment Import"),
    replace_mode: str = Form("replace"),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    upload, count, warnings = import_kegg_dataset(
        db=db,
        filename=file.filename or "kegg_results.csv",
        raw_bytes=raw_bytes,
        source=source,
        replace_mode=replace_mode,
        notes=notes,
    )
    return UploadResponseOut(
        message=f"Successfully imported {count} KEGG pathway record(s) from '{upload.original_filename}'.",
        upload=upload,
        imported_rows=count,
        warnings=warnings,
    )
