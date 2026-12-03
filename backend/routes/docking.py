"""API routes for Molecular Docking Results & CSV/TSV Upload (Module 4)."""

from typing import Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models import DockingResult
from schemas import DockingSummaryOut, UploadResponseOut
from services.import_service import import_docking_dataset

router = APIRouter(prefix="/api/docking", tags=["Molecular Docking"])


@router.get("", response_model=DockingSummaryOut, summary="Retrieve molecular docking results")
def get_docking_results(
    compound: Optional[str] = Query(default=None, description="Filter by compound name"),
    protein: Optional[str] = Query(default=None, description="Filter by target gene symbol or protein name"),
    db: Session = Depends(get_db),
):
    total_all = db.query(DockingResult).count()
    query = db.query(DockingResult)
    if compound and compound.strip():
        query = query.filter(DockingResult.compound_name.ilike(f"%{compound.strip()}%"))
    if protein and protein.strip():
        like = f"%{protein.strip()}%"
        query = query.filter(
            (DockingResult.target_gene.ilike(like)) | (DockingResult.target_protein.ilike(like))
        )
    rows = query.order_by(DockingResult.binding_energy.asc()).all()
    all_rows = db.query(DockingResult).all()
    status_counts = {"completed": 0, "failed": 0, "incomplete": 0}
    for item in all_rows:
        st = (item.status or "completed").lower()
        status_counts[st] = status_counts.get(st, 0) + 1

    if total_all == 0:
        return DockingSummaryOut(
            total_records=0,
            docking_performed=False,
            status_counts=status_counts,
            status_message="Docking analysis pending. Upload an AutoDock 4.2.6 / docking CSV or TSV file to populate results.",
            results=[],
        )

    return DockingSummaryOut(
        total_records=len(rows),
        docking_performed=True,
        status_counts=status_counts,
        status_message=(
            f"{len(rows)} docking record(s) displayed ({total_all} total: "
            f"{status_counts['completed']} completed, {status_counts['failed']} failed, "
            f"{status_counts['incomplete']} incomplete)."
        ),
        results=rows,
    )


@router.post("/upload", response_model=UploadResponseOut, summary="Upload molecular docking CSV/TSV file")
async def upload_docking_file(
    file: UploadFile = File(...),
    source: str = Form("AutoDock 4.2.6"),
    replace_mode: str = Form("replace"),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    upload, count, warnings = import_docking_dataset(
        db=db,
        filename=file.filename or "docking.csv",
        raw_bytes=raw_bytes,
        source=source,
        replace_mode=replace_mode,
        notes=notes,
    )
    return UploadResponseOut(
        message=f"Successfully imported {count} docking record(s) from '{upload.original_filename}'.",
        upload=upload,
        imported_rows=count,
        warnings=warnings,
    )
