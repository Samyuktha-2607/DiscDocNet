"""Targeted, dynamic SQLite context retrieval for the DiscDockNet Research Assistant."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field, asdict
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from services.formula_assistant import detect_formula_analysis
from sqlalchemy import func
from sqlalchemy.orm import Session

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


SUGGESTED_QUESTIONS: List[str] = [
    "What is DiscDockNet?",
    "What is intervertebral disc degeneration?",
    "Which compound had the best docking score against MMP13?",
    "Explain our PPI network.",
    "What are hub genes?",
    "What does GO enrichment tell us?",
    "Explain the difference between docking and experimental binding.",
    "What are the limitations of our research?",
]


@dataclass
class SourceCitation:
    """Compact provenance metadata indicating which database tables informed an answer."""

    module: str
    label: str
    record_count: int
    provenance: str


@dataclass
class RetrievedProjectContext:
    """Structured database context scoped strictly to the current researcher question."""

    question: str
    question_type: str  # conceptual, comparison, technical, limitation, result_interpretation
    intents: Set[str]
    matched_compounds: List[str]
    matched_genes: List[str]
    referenced_values: List[float]
    followup_topic: Optional[str]
    counts: Dict[str, int]
    uploads: List[Dict[str, Any]] = field(default_factory=list)
    compounds: List[Dict[str, Any]] = field(default_factory=list)
    proteins: List[Dict[str, Any]] = field(default_factory=list)
    docking_summary: Dict[str, Any] = field(default_factory=dict)
    docking_records: List[Dict[str, Any]] = field(default_factory=list)
    compound_targets: List[Dict[str, Any]] = field(default_factory=list)
    ppi_summary: Dict[str, Any] = field(default_factory=dict)
    hub_genes_summary: Dict[str, Any] = field(default_factory=dict)
    go_summary: Dict[str, Any] = field(default_factory=dict)
    kegg_summary: Dict[str, Any] = field(default_factory=dict)
    formula_analysis: Optional[Any] = None
    sources: List[SourceCitation] = field(default_factory=list)


def get_dataset_counts(db: Session) -> Dict[str, int]:
    """Return live table counts from the current SQLite session."""
    return {
        "compounds": db.query(Compound).count(),
        "proteins": db.query(Protein).count(),
        "compound_targets": db.query(CompoundTarget).count(),
        "compound_targets_with_activity": db.query(CompoundTarget)
        .filter(CompoundTarget.activity_value.isnot(None))
        .count(),
        "docking_results": db.query(DockingResult).count(),
        "ppi_edges": db.query(ProteinInteraction).count(),
        "hub_genes_distinct": db.query(HubGene.gene_symbol).distinct().count(),
        "hub_gene_records": db.query(HubGene).count(),
        "go_terms_total": db.query(GOResult).count(),
        "go_terms_significant": db.query(GOResult)
        .filter(GOResult.is_significant.is_(True))
        .count(),
        "kegg_pathways_total": db.query(KEGGResult).count(),
        "kegg_pathways_significant": db.query(KEGGResult)
        .filter(KEGGResult.is_significant.is_(True))
        .count(),
        "dataset_uploads": db.query(DatasetUpload).count(),
    }


def retrieve_project_context(
    db: Session,
    question: str,
    history: Optional[List[Dict[str, str]]] = None,
) -> RetrievedProjectContext:
    """Dynamically retrieve only database records relevant to the researcher's question."""
    history_list = history or []
    counts = get_dataset_counts(db)

    formula_analysis = detect_formula_analysis(db, question=question, history=history_list)
    if formula_analysis is not None:
        formula_sources = [
            SourceCitation(
                module="FormulaEngine",
                label=f"Formula & Python Calculator ({formula_analysis.formula.title})",
                record_count=1,
                provenance="Deterministic Python formula & numerical calculation engine",
            )
        ]
        for db_mod in formula_analysis.db_sources_used:
            formula_sources.append(
                SourceCitation(
                    module=db_mod,
                    label=f"DiscDockNet {db_mod}",
                    record_count=counts.get("docking_results" if db_mod == "DockingResult" else "ppi_edges", 1),
                    provenance=f"SQLite table used for formula inputs/provenance ({db_mod})",
                )
            )
        return RetrievedProjectContext(
            question=question,
            question_type="formula",
            intents={"formula", formula_analysis.formula.category},
            matched_compounds=[],
            matched_genes=[],
            referenced_values=[],
            followup_topic=formula_analysis.followup_mode,
            counts=counts,
            formula_analysis=formula_analysis,
            sources=formula_sources,
        )

    all_compounds = db.query(Compound).order_by(Compound.name.asc()).all()
    all_proteins = db.query(Protein).order_by(Protein.gene_symbol.asc()).all()

    matched_compounds, matched_genes = _detect_entities(
        question=question,
        history=history_list,
        all_compounds=all_compounds,
        all_proteins=all_proteins,
    )
    referenced_values = _extract_numeric_references(question)
    intents, followup_topic = _detect_intents(
        question=question,
        history=history_list,
        matched_compounds=matched_compounds,
        matched_genes=matched_genes,
        referenced_values=referenced_values,
    )
    question_type = _classify_question_type(question, intents, referenced_values)

    sources: List[SourceCitation] = []
    uploads = _fetch_latest_uploads(db) if ("limitations" in intents or "provenance" in intents) else []

    # Retrieve compound / protein details only when requested or matched by entity.
    include_all_compounds = any(
        k in question.lower()
        for k in ["what is discdocknet", "which compounds", "five compounds", "5 compounds", "all compounds", "nutraceuticals"]
    )
    compounds_data: List[Dict[str, Any]] = []
    if matched_compounds:
        compounds_data = [_serialize_compound(c) for c in all_compounds if c.name in matched_compounds]
        sources.append(
            SourceCitation(
                module="Compound",
                label="Compound Metadata",
                record_count=len(compounds_data),
                provenance="SQLite table: compounds",
            )
        )
    elif include_all_compounds or "compounds" in intents:
        compounds_data = [
            {"name": c.name, "pubchem_cid": c.pubchem_cid, "molecular_formula": c.molecular_formula}
            for c in all_compounds
        ]
        sources.append(
            SourceCitation(
                module="Compound",
                label="Nutraceutical Compounds",
                record_count=len(compounds_data),
                provenance="SQLite table: compounds",
            )
        )

    include_all_proteins = any(
        k in question.lower()
        for k in ["14 target", "14 protein", "fourteen", "all target", "all protein", "ivdd", "what is discdocknet"]
    )
    proteins_data: List[Dict[str, Any]] = []
    if matched_genes:
        proteins_data = [_serialize_protein(p) for p in all_proteins if p.gene_symbol in matched_genes]
        sources.append(
            SourceCitation(
                module="Protein",
                label="Target Protein Catalog",
                record_count=len(proteins_data),
                provenance="SQLite table: proteins",
            )
        )
    elif include_all_proteins or "proteins" in intents:
        proteins_data = [
            {"gene_symbol": p.gene_symbol, "protein_name": p.protein_name, "functional_category": p.functional_category, "pdb_id": p.pdb_id}
            for p in all_proteins
        ]
        sources.append(
            SourceCitation(
                module="Protein",
                label="IVDD Protein Targets",
                record_count=len(proteins_data),
                provenance="SQLite table: proteins",
            )
        )

    docking_summary: Dict[str, Any] = {}
    docking_records: List[Dict[str, Any]] = []
    if "docking" in intents or "limitations" in intents or (matched_compounds or matched_genes) and "ppi" not in intents and "go" not in intents and "kegg" not in intents:
        docking_summary, docking_records = _retrieve_docking(
            db=db,
            all_proteins=all_proteins,
            matched_compounds=matched_compounds,
            matched_genes=matched_genes,
            referenced_values=referenced_values,
            include_details=("docking" in intents or bool(matched_compounds or matched_genes or referenced_values)),
        )
        if counts["docking_results"] > 0 and ("docking" in intents or bool(docking_records)):
            sources.append(
                SourceCitation(
                    module="DockingResult",
                    label="Molecular Docking (AutoDock 4.2.6)",
                    record_count=len(docking_records) or counts["docking_results"],
                    provenance=f"SQLite table: docking_results ({docking_summary.get('upload_source', 'AutoDock 4.2.6')})",
                )
            )

    compound_targets: List[Dict[str, Any]] = []
    if "compound_targets" in intents or "limitations" in intents or (matched_compounds or matched_genes):
        compound_targets = _retrieve_compound_targets(
            db=db,
            matched_compounds=matched_compounds,
            matched_genes=matched_genes,
            referenced_values=referenced_values,
            include_all=("compound_targets" in intents or "limitations" in intents),
        )
        if compound_targets or "compound_targets" in intents:
            sources.append(
                SourceCitation(
                    module="CompoundTarget",
                    label="Curated Compound–Target Evidence",
                    record_count=len(compound_targets) if compound_targets else counts["compound_targets"],
                    provenance="SQLite table: compound_targets (ChEMBL / PubMed Central)",
                )
            )

    ppi_summary: Dict[str, Any] = {}
    if "ppi" in intents:
        ppi_summary = _retrieve_ppi(db, all_proteins=all_proteins, matched_genes=matched_genes)
        if counts["ppi_edges"] > 0:
            sources.append(
                SourceCitation(
                    module="ProteinInteraction",
                    label="PPI Network",
                    record_count=counts["ppi_edges"],
                    provenance=f"SQLite table: protein_interactions ({ppi_summary.get('source', 'STRING')})",
                )
            )

    hub_summary: Dict[str, Any] = {}
    if "hub_genes" in intents or ("ppi" in intents and "hub" in question.lower()):
        hub_summary = _retrieve_hub_genes(db, matched_genes=matched_genes)
        if counts["hub_gene_records"] > 0:
            sources.append(
                SourceCitation(
                    module="HubGene",
                    label="Hub Gene Rankings",
                    record_count=counts["hub_genes_distinct"],
                    provenance="SQLite table: hub_genes (Cytoscape / cytoHubba)",
                )
            )

    go_summary: Dict[str, Any] = {}
    if "go" in intents:
        go_summary = _retrieve_go(db, question=question, matched_genes=matched_genes)
        if counts["go_terms_total"] > 0:
            sources.append(
                SourceCitation(
                    module="GOResult",
                    label="GO Enrichment",
                    record_count=counts["go_terms_significant"],
                    provenance=f"SQLite table: go_results ({go_summary.get('source', 'g:Profiler')})",
                )
            )

    kegg_summary: Dict[str, Any] = {}
    if "kegg" in intents:
        kegg_summary = _retrieve_kegg(db, question=question, matched_genes=matched_genes)
        if counts["kegg_pathways_total"] > 0:
            sources.append(
                SourceCitation(
                    module="KEGGResult",
                    label="KEGG Pathway Enrichment",
                    record_count=counts["kegg_pathways_significant"],
                    provenance=f"SQLite table: kegg_results ({kegg_summary.get('source', 'KEGG')})",
                )
            )

    if not sources:
        sources.append(
            SourceCitation(
                module="ProjectSummary",
                label="DiscDockNet Project Overview",
                record_count=counts["compounds"] + counts["proteins"],
                provenance="SQLite tables: compounds, proteins",
            )
        )

    return RetrievedProjectContext(
        question=question,
        question_type=question_type,
        intents=intents,
        matched_compounds=matched_compounds,
        matched_genes=matched_genes,
        referenced_values=referenced_values,
        followup_topic=followup_topic,
        counts=counts,
        uploads=uploads,
        compounds=compounds_data,
        proteins=proteins_data,
        docking_summary=docking_summary,
        docking_records=docking_records,
        compound_targets=compound_targets,
        ppi_summary=ppi_summary,
        hub_genes_summary=hub_summary,
        go_summary=go_summary,
        kegg_summary=kegg_summary,
        sources=sources,
    )


def _extract_numeric_references(question: str) -> List[float]:
    matches = re.findall(r"[-+]?\d+(?:\.\d+)?", question)
    vals: List[float] = []
    for m in matches:
        try:
            vals.append(float(m))
        except ValueError:
            continue
    return vals


def _detect_entities(
    question: str,
    history: List[Dict[str, str]],
    all_compounds: List[Compound],
    all_proteins: List[Protein],
) -> Tuple[List[str], List[str]]:
    """Detect compound and target entities from the question, or follow-up history when needed."""
    q_lower = question.lower()
    matched_c = _match_compounds_in_text(q_lower, all_compounds)
    matched_g = _match_genes_in_text(question, all_proteins)

    # Carry forward recent context only when user appears to ask a follow-up ("it", "this", "that", "-10.59", etc.)
    is_short_or_followup = (
        len(question.split()) <= 12
        or any(tok in q_lower for tok in [" it", " its", " this", " that", " mean", " we ", " why ", " more", " same", " what about"])
    )
    if not matched_c and not matched_g and history and is_short_or_followup:
        for turn in reversed(history[-4:]):
            content = turn.get("content") or ""
            if not content:
                continue
            c_hits = _match_compounds_in_text(content.lower(), all_compounds)
            g_hits = _match_genes_in_text(content, all_proteins)
            if c_hits and not matched_c:
                matched_c = c_hits[:2]
            if g_hits and not matched_g:
                matched_g = g_hits[:2]
            if matched_c or matched_g:
                break

    return matched_c, matched_g


def _match_compounds_in_text(text_lower: str, all_compounds: List[Compound]) -> List[str]:
    hits: List[str] = []
    for c in all_compounds:
        if re.search(rf"\b{re.escape(c.name.lower())}\b", text_lower):
            hits.append(c.name)
        elif c.pubchem_cid and c.pubchem_cid in text_lower:
            hits.append(c.name)
    return hits


def _match_genes_in_text(text: str, all_proteins: List[Protein]) -> List[str]:
    upper = text.upper()
    lower = text.lower()
    hits: List[str] = []
    for p in all_proteins:
        sym = p.gene_symbol.upper()
        if re.search(rf"\b{re.escape(sym)}\b", upper):
            hits.append(p.gene_symbol)
        elif p.uniprot_id and p.uniprot_id.upper() in upper:
            hits.append(p.gene_symbol)
        elif p.pdb_id and p.pdb_id.upper() in upper:
            hits.append(p.gene_symbol)
        elif p.protein_name and len(p.protein_name) >= 6 and p.protein_name.lower() in lower:
            hits.append(p.gene_symbol)
    return hits


def _detect_intents(
    question: str,
    history: List[Dict[str, str]],
    matched_compounds: List[str],
    matched_genes: List[str],
    referenced_values: List[float],
) -> Tuple[Set[str], Optional[str]]:
    q = question.lower()
    intents: Set[str] = set()
    followup_topic: Optional[str] = None

    keyword_groups = {
        "overview": [
            "what is discdocknet",
            "about discdocknet",
            "what is intervertebral disc degeneration",
            "what is ivdd",
            "overview",
            "how does discdocknet work",
        ],
        "compounds": [
            "compound",
            "nutraceutical",
            "smiles",
            "logp",
            "lipinski",
            "molecular weight",
            "tpsa",
            "pubchem",
        ],
        "proteins": [
            "14 target",
            "14 protein",
            "fourteen",
            "which targets",
            "which proteins",
            "protein target",
            "uniprot",
            "pdb",
        ],
        "docking": [
            "dock",
            "autodock",
            "binding energy",
            "kcal",
            "best",
            "strongest",
            "lowest",
            "score",
            "rmsd",
            "h-bond",
            "hydrogen bond",
            "residue",
        ],
        "compound_targets": [
            "experiment",
            "experimental",
            "ic50",
            "ec50",
            "kd",
            "ki",
            "chembl",
            "bindingdb",
            "pmid",
            "pmc",
            "assay",
            "covalent",
            "activation",
            "inhibition",
            "association",
            "expression",
            "functional",
            "difference between docking",
        ],
        "ppi": [
            "ppi",
            "protein-protein",
            "protein–protein",
            "interaction network",
            "network",
            "string",
        ],
        "hub_genes": [
            "hub",
            "cytohubba",
            "centrality",
            "mcc",
            "betweenness",
            "closeness",
            "consensus",
        ],
        "go": [
            "go enrichment",
            "gene ontology",
            "biological process",
            "molecular function",
            "cellular component",
            "g:profiler",
        ],
        "kegg": [
            "kegg",
            "pathway",
            "hsa",
        ],
        "limitations": [
            "limitation",
            "caveat",
            "cannot establish",
            "can and cannot",
            "weakness",
            "missing",
            "treat",
            "cure",
            "clinical",
        ],
        "provenance": [
            "provenance",
            "upload",
            "dataset",
        ],
    }

    if re.search(r"\bgo\b", q):
        intents.add("go")

    for intent, terms in keyword_groups.items():
        if any(term in q for term in terms):
            intents.add(intent)

    # Numeric follow-ups like "What does -10.59 mean?" or "What does 8460 nM mean?"
    if any(v < 0 for v in referenced_values):
        intents.add("docking")
        followup_topic = "docking_score"
    elif referenced_values and ("mean" in q or "nM" in question or "uM" in question or "ic50" in q or "ec50" in q):
        intents.add("compound_targets")
        followup_topic = "experimental_activity"

    # Conversational follow-ups without explicit keywords (e.g., "Why?", "Explain more", "What about its interactions?")
    if not intents and history:
        for turn in reversed(history[-4:]):
            prev_text = (turn.get("content") or "").lower()
            if "autodock" in prev_text or "docking" in prev_text or "kcal/mol" in prev_text:
                intents.add("docking")
                followup_topic = "docking"
                break
            if "ppi" in prev_text or "protein-protein" in prev_text or "string" in prev_text:
                intents.add("ppi")
                followup_topic = "ppi"
                break
            if "hub gene" in prev_text or "cytohubba" in prev_text:
                intents.add("hub_genes")
                followup_topic = "hub_genes"
                break
            if "gene ontology" in prev_text or "go enrichment" in prev_text:
                intents.add("go")
                followup_topic = "go"
                break
            if "kegg" in prev_text or "pathway" in prev_text:
                intents.add("kegg")
                followup_topic = "kegg"
                break
            if "ic50" in prev_text or "ec50" in prev_text or "experimental" in prev_text:
                intents.add("compound_targets")
                followup_topic = "compound_targets"
                break

    if not intents:
        if matched_compounds or matched_genes:
            intents.update({"docking", "compound_targets"})
        else:
            intents.add("overview")

    return intents, followup_topic


def _classify_question_type(
    question: str,
    intents: Set[str],
    referenced_values: List[float],
) -> str:
    q = question.lower()
    if "limitations" in intents or any(k in q for k in ["limitation", "caveat", "cannot", "treat", "cure"]):
        return "limitation"
    if any(k in q for k in ["compare", "comparison", "difference between", "versus", " vs ", "better than"]):
        return "comparison"
    if any(k in q for k in ["why did we", "how did we", "how was", "methodology", "step by step", "why use", "why autodock"]):
        return "technical"
    if referenced_values or any(k in q for k in ["which compound", "best ", "our ", "ours", "score", "mean", "did we find", "top "]):
        return "result_interpretation"
    if any(q.startswith(p) for p in ["what is ", "what are ", "explain "]):
        if "our " in q or "ours" in q:
            return "result_interpretation"
        return "conceptual"
    return "result_interpretation"


def _fetch_latest_uploads(db: Session) -> List[Dict[str, Any]]:
    seen_types: Set[str] = set()
    latest: List[Dict[str, Any]] = []
    rows = db.query(DatasetUpload).order_by(DatasetUpload.uploaded_at.desc(), DatasetUpload.id.desc()).all()
    for row in rows:
        if row.dataset_type in seen_types:
            continue
        seen_types.add(row.dataset_type)
        latest.append(
            {
                "dataset_type": row.dataset_type,
                "source": row.source,
                "row_count": row.row_count,
            }
        )
    return latest


def _serialize_compound(c: Compound) -> Dict[str, Any]:
    return {
        "name": c.name,
        "pubchem_cid": c.pubchem_cid,
        "molecular_formula": c.molecular_formula,
        "molecular_weight": c.molecular_weight,
        "logp": c.logp,
        "description": c.description,
    }


def _serialize_protein(p: Protein) -> Dict[str, Any]:
    return {
        "gene_symbol": p.gene_symbol,
        "protein_name": p.protein_name,
        "uniprot_id": p.uniprot_id,
        "pdb_id": p.pdb_id,
        "functional_category": p.functional_category,
        "description": p.description,
    }


def _retrieve_docking(
    db: Session,
    all_proteins: List[Protein],
    matched_compounds: List[str],
    matched_genes: List[str],
    referenced_values: List[float],
    include_details: bool,
) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    all_rows = (
        db.query(DockingResult)
        .order_by(DockingResult.binding_energy.asc(), DockingResult.id.asc())
        .all()
    )
    docked_genes = sorted({r.target_gene for r in all_rows})
    catalog_genes = [p.gene_symbol for p in all_proteins]
    undocked_genes = [g for g in catalog_genes if g not in set(docked_genes)]

    upload = (
        db.query(DatasetUpload)
        .filter(DatasetUpload.dataset_type == "docking")
        .order_by(DatasetUpload.uploaded_at.desc(), DatasetUpload.id.desc())
        .first()
    )

    summary = {
        "total_records": len(all_rows),
        "software": sorted({r.docking_software for r in all_rows}),
        "docked_targets": docked_genes,
        "targets_without_docking_records": undocked_genes,
        "upload_source": upload.source if upload else "AutoDock 4.2.6",
    }

    if not include_details:
        return summary, []

    # Match exact referenced energy (e.g. "-10.59") first if supplied as a follow-up
    value_matches = []
    neg_vals = [v for v in referenced_values if v < 0]
    if neg_vals:
        value_matches = [
            r
            for r in all_rows
            if r.binding_energy is not None and any(abs(r.binding_energy - nv) < 0.05 for nv in neg_vals)
        ]

    if value_matches:
        filtered = value_matches
    else:
        filtered = all_rows
        if matched_compounds:
            cset = set(matched_compounds)
            filtered = [r for r in filtered if r.compound_name in cset]
        if matched_genes:
            gset = set(matched_genes)
            filtered = [r for r in filtered if r.target_gene in gset]

    records = [
        {
            "compound_name": r.compound_name,
            "target_gene": r.target_gene,
            "pdb_id": r.pdb_id,
            "docking_software": r.docking_software,
            "binding_energy_kcal_mol": r.binding_energy,
            "hydrogen_bond_count": r.hydrogen_bond_count,
            "interacting_residues": r.interacting_residues,
        }
        for r in filtered[:8]
    ]
    return summary, records


def _retrieve_compound_targets(
    db: Session,
    matched_compounds: List[str],
    matched_genes: List[str],
    referenced_values: List[float],
    include_all: bool,
) -> List[Dict[str, Any]]:
    rows = (
        db.query(CompoundTarget)
        .order_by(CompoundTarget.compound_name.asc(), CompoundTarget.gene_symbol.asc(), CompoundTarget.id.asc())
        .all()
    )

    pos_vals = [v for v in referenced_values if v > 0]
    if pos_vals:
        val_hits = [
            r
            for r in rows
            if r.activity_value is not None and any(abs(r.activity_value - pv) < 1.0 for pv in pos_vals)
        ]
        if val_hits:
            rows = val_hits

    if matched_compounds or matched_genes:
        cset = set(matched_compounds)
        gset = set(matched_genes)
        narrowed = [
            r
            for r in rows
            if (not cset or r.compound_name in cset) and (not gset or r.gene_symbol in gset)
        ]
        selected = narrowed if narrowed or not include_all else rows
    elif include_all:
        selected = rows
    else:
        selected = rows[:5]

    return [
        {
            "compound_name": r.compound_name,
            "gene_symbol": r.gene_symbol,
            "interaction_type": r.interaction_type,
            "activity_type": r.activity_type,
            "activity_value": r.activity_value,
            "activity_units": r.activity_units,
            "assay_id": r.assay_id,
            "pmid": r.pmid,
            "evidence_source": r.evidence_source,
        }
        for r in selected[:8]
    ]


def _retrieve_ppi(
    db: Session,
    all_proteins: List[Protein],
    matched_genes: List[str],
) -> Dict[str, Any]:
    edges = (
        db.query(ProteinInteraction)
        .order_by(ProteinInteraction.combined_score.desc(), ProteinInteraction.id.asc())
        .all()
    )
    if not edges:
        return {"total_edges": 0, "status": "Pending import"}

    degree: Counter[str] = Counter()
    for e in edges:
        degree[e.protein_a] += 1
        degree[e.protein_b] += 1

    catalog_syms = [p.gene_symbol for p in all_proteins]
    isolated = [sym for sym in catalog_syms if degree.get(sym, 0) == 0]

    upload = (
        db.query(DatasetUpload)
        .filter(DatasetUpload.dataset_type == "ppi")
        .order_by(DatasetUpload.uploaded_at.desc(), DatasetUpload.id.desc())
        .first()
    )

    focused_edges = edges
    if matched_genes:
        gset = set(matched_genes)
        focused_edges = [e for e in edges if e.protein_a in gset or e.protein_b in gset]

    return {
        "total_edges": len(edges),
        "connected_proteins": len(degree),
        "isolated_catalog_proteins": isolated,
        "source": upload.source if upload else edges[0].interaction_source,
        "top_connected_proteins": [{"gene_symbol": g, "connections": d} for g, d in degree.most_common(6)],
        "representative_edges": [
            {
                "protein_a": e.protein_a,
                "protein_b": e.protein_b,
                "combined_score": e.combined_score,
            }
            for e in focused_edges[:6]
        ],
    }


def _retrieve_hub_genes(db: Session, matched_genes: List[str]) -> Dict[str, Any]:
    rows = db.query(HubGene).order_by(HubGene.ranking.asc(), HubGene.centrality_score.desc()).all()
    if not rows:
        return {"total_records": 0, "status": "Pending import"}

    algorithms = sorted({r.algorithm for r in rows})
    consensus_rows = [r for r in rows if r.algorithm.lower() == "consensus"]
    if not consensus_rows:
        consensus_rows = [r for r in rows if r.algorithm == algorithms[0]]

    matched_rows = (
        [r for r in rows if r.gene_symbol in set(matched_genes)] if matched_genes else []
    )

    return {
        "distinct_genes": len({r.gene_symbol for r in rows}),
        "algorithms": algorithms,
        "top_hub_genes": [
            {
                "ranking": r.ranking,
                "gene_symbol": r.gene_symbol,
                "protein_name": r.protein_name,
                "algorithm": r.algorithm,
                "centrality_score": r.centrality_score,
            }
            for r in consensus_rows[:6]
        ],
        "matched_gene_rankings": [
            {
                "gene_symbol": r.gene_symbol,
                "algorithm": r.algorithm,
                "ranking": r.ranking,
                "centrality_score": r.centrality_score,
            }
            for r in matched_rows[:8]
        ],
    }


def _retrieve_go(
    db: Session,
    question: str,
    matched_genes: List[str],
) -> Dict[str, Any]:
    total = db.query(GOResult).count()
    if total == 0:
        return {"total_records": 0, "status": "Pending import"}

    cat_rows = db.query(GOResult.category, func.count(GOResult.id)).group_by(GOResult.category).all()
    sig_cat_rows = (
        db.query(GOResult.category, func.count(GOResult.id))
        .filter(GOResult.is_significant.is_(True))
        .group_by(GOResult.category)
        .all()
    )
    sig_map = dict(sig_cat_rows)

    upload = (
        db.query(DatasetUpload)
        .filter(DatasetUpload.dataset_type == "go")
        .order_by(DatasetUpload.uploaded_at.desc(), DatasetUpload.id.desc())
        .first()
    )

    top_sig = (
        db.query(GOResult)
        .filter(GOResult.is_significant.is_(True))
        .order_by(GOResult.p_value.asc(), GOResult.id.asc())
        .limit(6)
        .all()
    )

    # Identify key IVDD-relevant biological themes actually represented in significant GO terms
    theme_patterns = {
        "extracellular_matrix": ["extracellular matrix", "collagen", "matrix"],
        "inflammation_cytokines": ["cytokine", "inflammatory", "interleukin", "nf-kappab", "inflammasome"],
        "apoptosis_cell_death": ["apoptotic", "apoptosis", "cell death"],
        "proteolysis_catabolism": ["proteolysis", "metabolic process", "catabolic"],
    }
    observed_themes: List[Dict[str, Any]] = []
    for theme_key, patterns in theme_patterns.items():
        sample = None
        for pat in patterns:
            hit = (
                db.query(GOResult)
                .filter(GOResult.is_significant.is_(True), GOResult.term_name.ilike(f"%{pat}%"))
                .order_by(GOResult.p_value.asc())
                .first()
            )
            if hit:
                sample = hit
                break
        if sample:
            observed_themes.append(
                {
                    "theme": theme_key,
                    "example_term_id": sample.term_id,
                    "example_term_name": sample.term_name,
                    "p_value": sample.p_value,
                }
            )

    gene_matched_terms: List[GOResult] = []
    if matched_genes:
        gene_matched_terms = (
            db.query(GOResult)
            .filter(GOResult.is_significant.is_(True), GOResult.genes.ilike(f"%{matched_genes[0]}%"))
            .order_by(GOResult.p_value.asc())
            .limit(4)
            .all()
        )

    keyword_terms = _search_terms_in_text(
        query=db.query(GOResult),
        column=GOResult.term_name,
        question=question,
        order_col=GOResult.p_value.asc(),
    )

    return {
        "total_records": total,
        "significant_total": sum(sig_map.values()),
        "source": upload.source if upload else "g:Profiler GO enrichment",
        "by_category": [
            {"category": cat, "total": cnt, "significant": sig_map.get(cat, 0)}
            for cat, cnt in sorted(cat_rows)
        ],
        "key_biological_themes": observed_themes,
        "top_significant_examples": [_serialize_go(r) for r in top_sig],
        "gene_matched_examples": [_serialize_go(r) for r in gene_matched_terms],
        "keyword_matched_examples": [_serialize_go(r) for r in keyword_terms],
    }


def _retrieve_kegg(
    db: Session,
    question: str,
    matched_genes: List[str],
) -> Dict[str, Any]:
    total = db.query(KEGGResult).count()
    if total == 0:
        return {"total_records": 0, "status": "Pending import"}

    sig_count = db.query(KEGGResult).filter(KEGGResult.is_significant.is_(True)).count()
    upload = (
        db.query(DatasetUpload)
        .filter(DatasetUpload.dataset_type == "kegg")
        .order_by(DatasetUpload.uploaded_at.desc(), DatasetUpload.id.desc())
        .first()
    )

    top_sig = (
        db.query(KEGGResult)
        .filter(KEGGResult.is_significant.is_(True))
        .order_by(KEGGResult.p_value.asc(), KEGGResult.id.asc())
        .limit(6)
        .all()
    )

    gene_matched: List[KEGGResult] = []
    if matched_genes:
        gene_matched = (
            db.query(KEGGResult)
            .filter(KEGGResult.genes.ilike(f"%{matched_genes[0]}%"))
            .order_by(KEGGResult.p_value.asc())
            .limit(4)
            .all()
        )

    keyword_pathways = _search_terms_in_text(
        query=db.query(KEGGResult),
        column=KEGGResult.pathway_name,
        question=question,
        order_col=KEGGResult.p_value.asc(),
    )

    return {
        "total_records": total,
        "significant_total": sig_count,
        "source": upload.source if upload else "KEGG enrichment",
        "top_significant_examples": [_serialize_kegg(r) for r in top_sig],
        "gene_matched_examples": [_serialize_kegg(r) for r in gene_matched],
        "keyword_matched_examples": [_serialize_kegg(r) for r in keyword_pathways],
    }


def _search_terms_in_text(query, column, question: str, order_col) -> List[Any]:
    stopwords = {
        "what", "does", "tell", "about", "which", "with", "from", "explain",
        "show", "pathway", "pathways", "enrichment", "disc", "mean", "meanings",
    }
    tokens = [
        tok
        for tok in re.findall(r"[a-zA-Z0-9_-]{4,}", question.lower())
        if tok not in stopwords
    ]
    for tok in tokens[:3]:
        hits = query.filter(column.ilike(f"%{tok}%")).order_by(order_col).limit(4).all()
        if hits:
            return hits
    return []


def _serialize_go(r: GOResult) -> Dict[str, Any]:
    return {
        "category": r.category,
        "term_id": r.term_id,
        "term_name": r.term_name,
        "gene_count": r.gene_count,
        "p_value": r.p_value,
        "is_significant": r.is_significant,
    }


def _serialize_kegg(r: KEGGResult) -> Dict[str, Any]:
    return {
        "pathway_id": r.pathway_id,
        "pathway_name": r.pathway_name,
        "gene_count": r.gene_count,
        "p_value": r.p_value,
        "is_significant": r.is_significant,
    }
