"""API routes for Nutraceutical Compounds (Module 2)."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from database import get_db
from models import Compound
from schemas import CompoundOut

router = APIRouter(prefix="/api/compounds", tags=["Compounds"])


def _serialize_compound(comp: Compound) -> CompoundOut:
    return CompoundOut(
        id=comp.id,
        name=comp.name,
        pubchem_cid=comp.pubchem_cid,
        molecular_formula=comp.molecular_formula,
        molecular_weight=comp.molecular_weight,
        smiles=comp.smiles,
        inchi_key=comp.inchi_key,
        logp=comp.logp,
        hbd=comp.hbd,
        hba=comp.hba,
        tpsa=comp.tpsa,
        rotatable_bonds=comp.rotatable_bonds,
        sdf_filename=comp.sdf_filename,
        structure_svg=comp.structure_svg,
        description=comp.description,
        data_origin=comp.data_origin,
        associated_targets=comp.target_links,
    )


@router.get("", response_model=List[CompoundOut], summary="Get all nutraceutical compounds")
def list_compounds(db: Session = Depends(get_db)):
    compounds = (
        db.query(Compound)
        .options(joinedload(Compound.target_links))
        .order_by(Compound.id)
        .all()
    )
    return [_serialize_compound(c) for c in compounds]


@router.get("/search", response_model=List[CompoundOut], summary="Search compounds by name, CID, formula, or SMILES")
def search_compounds(
    q: Optional[str] = Query(default="", description="Search term"),
    db: Session = Depends(get_db),
):
    term = (q or "").strip()
    query = db.query(Compound).options(joinedload(Compound.target_links))
    if term:
        like = f"%{term}%"
        query = query.filter(
            or_(
                Compound.name.ilike(like),
                Compound.pubchem_cid.ilike(like),
                Compound.molecular_formula.ilike(like),
                Compound.smiles.ilike(like),
                Compound.description.ilike(like),
            )
        )
    return [_serialize_compound(c) for c in query.order_by(Compound.id).all()]


@router.get("/{compound_id}", response_model=CompoundOut, summary="Get compound details by ID")
def get_compound(compound_id: int, db: Session = Depends(get_db)):
    comp = (
        db.query(Compound)
        .options(joinedload(Compound.target_links))
        .filter(Compound.id == compound_id)
        .first()
    )
    if comp is None:
        raise HTTPException(status_code=404, detail=f"Compound with id={compound_id} not found.")
    return _serialize_compound(comp)
