"""API routes for Dashboard (Module 1), Global Search (Module 9), Reports (Module 10), and Dataset Management."""

from collections import Counter
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from database import get_db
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
from schemas import (
    CompoundOut,
    DashboardStatsOut,
    DatasetUploadOut,
    SearchResponseOut,
    UploadResponseOut,
)
from services.import_service import (
    import_compound_target_dataset,
    import_docking_dataset,
    import_gene_disease_dataset,
    import_go_dataset,
    import_hub_genes_dataset,
    import_kegg_dataset,
    import_ppi_dataset,
)
from services.report_service import export_section_csv, generate_research_summary_pdf

router = APIRouter(prefix="/api", tags=["Dashboard, Search, Datasets & Reports"])


@router.get("/dashboard", response_model=DashboardStatsOut, summary="Get research dashboard summary metrics")
def get_dashboard(db: Session = Depends(get_db)):
    compounds = db.query(Compound).order_by(Compound.id).all()
    proteins = db.query(Protein).order_by(Protein.id).all()
    docking_all = db.query(DockingResult).all()
    docking_count = len(docking_all)
    docking_status_counts = {"completed": 0, "failed": 0, "incomplete": 0}
    for d in docking_all:
        st = (d.status or "completed").lower()
        docking_status_counts[st] = docking_status_counts.get(st, 0) + 1
    ppi_count = db.query(ProteinInteraction).count()
    hub_count = db.query(HubGene.gene_symbol).distinct().count()
    go_count = db.query(GOResult).count()
    sig_go_count = db.query(GOResult).filter(GOResult.is_significant.is_(True)).count()
    kegg_count = db.query(KEGGResult).count()
    sig_kegg_count = db.query(KEGGResult).filter(KEGGResult.is_significant.is_(True)).count()
    ct_count = db.query(CompoundTarget).count()
    recent_uploads = (
        db.query(DatasetUpload).order_by(DatasetUpload.uploaded_at.desc()).limit(10).all()
    )

    cat_counts = Counter(p.functional_category or "Uncategorized" for p in proteins)

    return DashboardStatsOut(
        project_title=(
            "DiscDockNet: Integrated Molecular Docking and Network-Based Analysis Reveals "
            "Multitarget Interaction Patterns of Nutraceutical Compounds in Intervertebral Disc Degeneration"
        ),
        project_description=(
            "An integrated bioinformatics platform organizing molecular docking records (AutoDock 4.2.6), "
            "IVDD-associated target catalogs (Open Targets / DisGeNET), protein-protein interaction networks (STRING), "
            "hub gene rankings (Cytoscape / cytoHubba), and functional enrichment analyses (GO & KEGG) across five "
            "nutraceutical compounds: Curcumin, Quercetin, Resveratrol, Melatonin, and Baicalein."
        ),
        compounds_count=len(compounds),
        proteins_count=len(proteins),
        compound_target_count=ct_count,
        docking_records_count=docking_count,
        docking_status_counts=docking_status_counts,
        ppi_edges_count=ppi_count,
        hub_genes_count=hub_count,
        go_terms_count=go_count,
        significant_go_terms_count=sig_go_count,
        kegg_pathways_count=kegg_count,
        significant_pathways_count=sig_kegg_count,
        docking_performed=docking_count > 0,
        ppi_imported=ppi_count > 0,
        hub_genes_imported=hub_count > 0,
        go_imported=go_count > 0,
        kegg_imported=kegg_count > 0,
        recent_uploads=recent_uploads,
        compounds_overview=[
            {
                "name": c.name,
                "molecular_weight": c.molecular_weight,
                "logp": c.logp,
                "tpsa": c.tpsa,
                "hbd": c.hbd,
                "hba": c.hba,
                "pubchem_cid": c.pubchem_cid,
            }
            for c in compounds
        ],
        proteins_by_category=[
            {"category": cat, "count": count} for cat, count in sorted(cat_counts.items())
        ],
    )


@router.get("/search", response_model=SearchResponseOut, summary="Global search across compounds, proteins, PDB IDs, and imported analyses")
def global_search(
    q: str = Query(..., min_length=1, description="Search query (compound, protein, gene symbol, PDB ID, pathway)"),
    db: Session = Depends(get_db),
):
    term = q.strip()
    like = f"%{term}%"

    compounds = (
        db.query(Compound)
        .options(joinedload(Compound.target_links))
        .filter(
            or_(
                Compound.name.ilike(like),
                Compound.pubchem_cid.ilike(like),
                Compound.molecular_formula.ilike(like),
                Compound.smiles.ilike(like),
            )
        )
        .all()
    )
    compound_out = [
        CompoundOut(
            id=c.id,
            name=c.name,
            pubchem_cid=c.pubchem_cid,
            molecular_formula=c.molecular_formula,
            molecular_weight=c.molecular_weight,
            smiles=c.smiles,
            inchi_key=c.inchi_key,
            logp=c.logp,
            hbd=c.hbd,
            hba=c.hba,
            tpsa=c.tpsa,
            rotatable_bonds=c.rotatable_bonds,
            sdf_filename=c.sdf_filename,
            structure_svg=c.structure_svg,
            description=c.description,
            data_origin=c.data_origin,
            associated_targets=c.target_links,
        )
        for c in compounds
    ]

    proteins = (
        db.query(Protein)
        .filter(
            or_(
                Protein.gene_symbol.ilike(like),
                Protein.protein_name.ilike(like),
                Protein.pdb_id.ilike(like),
                Protein.uniprot_id.ilike(like),
                Protein.functional_category.ilike(like),
            )
        )
        .all()
    )

    docking = (
        db.query(DockingResult)
        .filter(
            or_(
                DockingResult.compound_name.ilike(like),
                DockingResult.target_gene.ilike(like),
                DockingResult.target_protein.ilike(like),
                DockingResult.pdb_id.ilike(like),
            )
        )
        .all()
    )

    hubs = (
        db.query(HubGene)
        .filter(or_(HubGene.gene_symbol.ilike(like), HubGene.protein_name.ilike(like)))
        .order_by(HubGene.ranking.asc())
        .all()
    )

    go_rows = (
        db.query(GOResult)
        .filter(or_(GOResult.term_id.ilike(like), GOResult.term_name.ilike(like), GOResult.genes.ilike(like)))
        .all()
    )

    kegg_rows = (
        db.query(KEGGResult)
        .filter(
            or_(
                KEGGResult.pathway_id.ilike(like),
                KEGGResult.pathway_name.ilike(like),
                KEGGResult.genes.ilike(like),
            )
        )
        .all()
    )

    return SearchResponseOut(
        query=term,
        compounds=compound_out,
        proteins=proteins,
        docking_results=docking,
        hub_genes=hubs,
        go_results=go_rows,
        kegg_results=kegg_rows,
    )


@router.get("/datasets/uploads", response_model=List[DatasetUploadOut], summary="List all imported dataset upload records")
def list_dataset_uploads(db: Session = Depends(get_db)):
    return db.query(DatasetUpload).order_by(DatasetUpload.uploaded_at.desc()).all()


@router.post("/datasets/upload/{dataset_type}", response_model=UploadResponseOut, summary="Upload a CSV/TSV/JSON dataset by type")
async def upload_dataset_by_type(
    dataset_type: str,
    file: UploadFile = File(...),
    source: str = Form("User Upload"),
    replace_mode: str = Form("replace"),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    importers = {
        "docking": import_docking_dataset,
        "ppi": import_ppi_dataset,
        "hub_genes": import_hub_genes_dataset,
        "go": import_go_dataset,
        "kegg": import_kegg_dataset,
        "compound_targets": import_compound_target_dataset,
        "gene_disease": import_gene_disease_dataset,
    }
    fn = importers.get(dataset_type)
    if fn is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported dataset_type '{dataset_type}'. Allowed values: {', '.join(importers.keys())}.",
        )
    if replace_mode not in {"replace", "replace_uploaded", "append"}:
        raise HTTPException(
            status_code=400,
            detail="replace_mode must be 'replace', 'replace_uploaded', or 'append'.",
        )
    if replace_mode == "replace_uploaded" and dataset_type != "compound_targets":
        raise HTTPException(
            status_code=400,
            detail="replace_mode 'replace_uploaded' is only supported for 'compound_targets'.",
        )

    raw_bytes = await file.read()
    upload, count, warnings = fn(
        db=db,
        filename=file.filename or f"{dataset_type}.csv",
        raw_bytes=raw_bytes,
        source=source,
        replace_mode=replace_mode,
        notes=notes,
    )
    return UploadResponseOut(
        message=f"Successfully imported {count} record(s) into '{dataset_type}'.",
        upload=upload,
        imported_rows=count,
        warnings=warnings,
    )


@router.delete("/datasets/{dataset_type}", summary="Clear imported dataset rows back to pending state")
def clear_dataset(dataset_type: str, db: Session = Depends(get_db)):
    model_map = {
        "docking": DockingResult,
        "ppi": ProteinInteraction,
        "hub_genes": HubGene,
        "go": GOResult,
        "kegg": KEGGResult,
        "compound_targets": CompoundTarget,
    }
    model = model_map.get(dataset_type)
    if model is None:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot clear '{dataset_type}'. Clearable datasets: {', '.join(model_map.keys())}.",
        )
    deleted = db.query(model).delete()
    db.commit()
    return {"message": f"Cleared {deleted} record(s) from '{dataset_type}'. Status reset to pending."}


@router.get("/reports/csv/{section}", summary="Export research module data as CSV")
def download_csv_report(section: str, db: Session = Depends(get_db)):
    try:
        csv_text, filename = export_section_csv(db, section)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return Response(
        content=csv_text,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/reports/pdf", summary="Download PDF research summary report")
def download_pdf_report(db: Session = Depends(get_db)):
    pdf_bytes = generate_research_summary_pdf(db)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="DiscDockNet_Research_Summary.pdf"'},
    )
