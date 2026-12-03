"""API routes for IVDD-associated Proteins (Module 3)."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from models import Protein
from schemas import ProteinOut

router = APIRouter(prefix="/api/proteins", tags=["Proteins"])


@router.get("", response_model=List[ProteinOut], summary="Get all IVDD-associated proteins")
def list_proteins(
    category: Optional[str] = Query(default=None, description="Optional functional category filter"),
    db: Session = Depends(get_db),
):
    query = db.query(Protein)
    if category and category.strip():
        query = query.filter(Protein.functional_category == category.strip())
    return query.order_by(Protein.id).all()


@router.get("/search", response_model=List[ProteinOut], summary="Search proteins by gene symbol, protein name, UniProt, or PDB ID")
def search_proteins(
    q: Optional[str] = Query(default="", description="Search term"),
    db: Session = Depends(get_db),
):
    term = (q or "").strip()
    query = db.query(Protein)
    if term:
        like = f"%{term}%"
        query = query.filter(
            or_(
                Protein.gene_symbol.ilike(like),
                Protein.protein_name.ilike(like),
                Protein.uniprot_id.ilike(like),
                Protein.pdb_id.ilike(like),
                Protein.functional_category.ilike(like),
                Protein.description.ilike(like),
            )
        )
    return query.order_by(Protein.id).all()


@router.get("/{protein_id}", response_model=ProteinOut, summary="Get protein details by ID")
def get_protein(protein_id: int, db: Session = Depends(get_db)):
    prot = db.query(Protein).filter(Protein.id == protein_id).first()
    if prot is None:
        raise HTTPException(status_code=404, detail=f"Protein with id={protein_id} not found.")
    return prot
