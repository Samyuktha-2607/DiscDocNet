"""API routes for PPI Network (Module 5) and Hub Genes (Module 6)."""

from collections import Counter
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models import HubGene, Protein, ProteinInteraction
from schemas import (
    HubGenesResponseOut,
    PPINetworkEdge,
    PPINetworkNode,
    PPINetworkOut,
    UploadResponseOut,
)
from services.import_service import import_hub_genes_dataset, import_ppi_dataset

router = APIRouter(prefix="/api", tags=["PPI Network & Hub Genes"])


@router.get("/ppi", response_model=PPINetworkOut, summary="Retrieve PPI network nodes and edges for Cytoscape.js")
def get_ppi_network(
    min_score: Optional[float] = Query(default=None, description="Optional minimum combined score filter"),
    db: Session = Depends(get_db),
):
    query = db.query(ProteinInteraction)
    if min_score is not None:
        query = query.filter(ProteinInteraction.combined_score >= min_score)
    interactions = query.all()

    total_edges_in_db = db.query(ProteinInteraction).count()
    if total_edges_in_db == 0:
        return PPINetworkOut(
            has_data=False,
            status_message="PPI network analysis pending. Import a STRING CSV/TSV or JSON network file to render the interactome.",
            node_count=0,
            edge_count=0,
            nodes=[],
            edges=[],
        )

    degree_counter: Counter = Counter()
    edge_list: List[PPINetworkEdge] = []
    seen_nodes = set()

    for idx, edge in enumerate(interactions, start=1):
        a = edge.protein_a
        b = edge.protein_b
        seen_nodes.add(a)
        seen_nodes.add(b)
        degree_counter[a] += 1
        degree_counter[b] += 1
        edge_list.append(
            PPINetworkEdge(
                id=f"e_{edge.id}_{idx}",
                source=a,
                target=b,
                combined_score=edge.combined_score,
                experimental_score=edge.experimental_score,
                database_score=edge.database_score,
                textmining_score=edge.textmining_score,
                coexpression_score=edge.coexpression_score,
                interaction_source=edge.interaction_source,
            )
        )

    proteins_map: Dict[str, Protein] = {
        p.gene_symbol.upper(): p for p in db.query(Protein).all()
    }
    hubs_map: Dict[str, HubGene] = {}
    all_hubs = db.query(HubGene).order_by(HubGene.ranking.asc()).all()
    # Prefer Consensus primary ranking, else MCC, else all rows when multiple algorithms are stored
    consensus_hubs = [h for h in all_hubs if (h.algorithm or "").lower() == "consensus"]
    mcc_hubs = [h for h in all_hubs if (h.algorithm or "").lower() == "mcc"]
    preferred = consensus_hubs or mcc_hubs or all_hubs
    for h in preferred:
        key = h.gene_symbol.upper()
        if key not in hubs_map:
            hubs_map[key] = h

    nodes: List[PPINetworkNode] = []
    for symbol in sorted(seen_nodes):
        prot = proteins_map.get(symbol.upper())
        hub = hubs_map.get(symbol.upper())
        nodes.append(
            PPINetworkNode(
                id=symbol,
                label=symbol,
                protein_name=prot.protein_name if prot else None,
                pdb_id=prot.pdb_id if prot else None,
                functional_category=prot.functional_category if prot else None,
                degree=degree_counter[symbol],
                is_hub=bool(hub is not None and hub.ranking <= 5),
                hub_rank=hub.ranking if hub else None,
            )
        )

    return PPINetworkOut(
        has_data=True,
        status_message=f"Loaded {len(nodes)} protein node(s) and {len(edge_list)} interaction edge(s).",
        node_count=len(nodes),
        edge_count=len(edge_list),
        nodes=nodes,
        edges=edge_list,
    )


@router.post("/ppi/upload", response_model=UploadResponseOut, summary="Upload PPI network CSV, TSV, or JSON file")
async def upload_ppi_file(
    file: UploadFile = File(...),
    source: str = Form("STRING"),
    replace_mode: str = Form("replace"),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    upload, count, warnings = import_ppi_dataset(
        db=db,
        filename=file.filename or "ppi.tsv",
        raw_bytes=raw_bytes,
        source=source,
        replace_mode=replace_mode,
        notes=notes,
    )
    return UploadResponseOut(
        message=f"Successfully imported {count} PPI interaction(s) from '{upload.original_filename}'.",
        upload=upload,
        imported_rows=count,
        warnings=warnings,
    )


@router.get("/hub-genes", response_model=HubGenesResponseOut, summary="Retrieve hub gene rankings from Cytoscape/cytoHubba")
def get_hub_genes(
    algorithm: Optional[str] = Query(default=None, description="Optional algorithm filter (e.g. MCC, Degree)"),
    db: Session = Depends(get_db),
):
    total_all = db.query(HubGene).count()
    if total_all == 0:
        return HubGenesResponseOut(
            has_data=False,
            status_message="Hub gene analysis pending. Import a Cytoscape / cytoHubba CSV or TSV result file.",
            total_records=0,
            results=[],
        )

    query = db.query(HubGene)
    if algorithm and algorithm.strip():
        query = query.filter(HubGene.algorithm.ilike(algorithm.strip()))
    rows = query.order_by(HubGene.ranking.asc()).all()
    return HubGenesResponseOut(
        has_data=True,
        status_message=f"{len(rows)} hub gene record(s) imported.",
        total_records=len(rows),
        results=rows,
    )


@router.post("/hub-genes/upload", response_model=UploadResponseOut, summary="Upload cytoHubba hub gene CSV/TSV file")
async def upload_hub_genes_file(
    file: UploadFile = File(...),
    source: str = Form("Cytoscape cytoHubba"),
    replace_mode: str = Form("replace"),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    upload, count, warnings = import_hub_genes_dataset(
        db=db,
        filename=file.filename or "hub_genes.csv",
        raw_bytes=raw_bytes,
        source=source,
        replace_mode=replace_mode,
        notes=notes,
    )
    return UploadResponseOut(
        message=f"Successfully imported {count} hub gene ranking(s) from '{upload.original_filename}'.",
        upload=upload,
        imported_rows=count,
        warnings=warnings,
    )
