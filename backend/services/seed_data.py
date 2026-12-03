"""Reference seed data and database initialization for DiscDockNet.

IMPORTANT DATA INTEGRITY NOTE:
- Only curated reference metadata for the 5 nutraceutical compounds and 14 IVDD-associated
  proteins are seeded here (and mirrored to datasets/processed/compounds.csv & proteins.csv).
- DockingResults, CompoundTargets, ProteinInteractions, HubGenes, GOResults, and KEGGResults
  are intentionally kept EMPTY until authentic experimental/computational files are imported.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

from sqlalchemy.orm import Session

from database import PROJECT_ROOT
from models import Compound, Protein
from services.sdf_parser import extract_rdkit_properties, generate_structure_svg


COMPOUNDS_DIR = PROJECT_ROOT / "datasets" / "raw" / "compounds"
PROCESSED_DIR = PROJECT_ROOT / "datasets" / "processed"


REFERENCE_COMPOUNDS: List[Dict[str, object]] = [
    {
        "name": "Curcumin",
        "pubchem_cid": "969516",
        "molecular_formula": "C21H20O6",
        "molecular_weight": 368.38,
        "smiles": "COC1=C(C=CC(=C1)/C=C/C(=O)CC(=O)/C=C/C2=CC(=C(C=C2)O)OC)O",
        "inchi_key": "VFLDPWHFBUODDF-FCXRPNKRSA-N",
        "logp": 3.2,
        "hbd": 2,
        "hba": 6,
        "tpsa": 93.1,
        "rotatable_bonds": 8,
        "sdf_filename": "Curcumin.sdf",
        "description": (
            "Polyphenolic diarylheptanoid derived from Curcuma longa rhizomes; "
            "investigated in disc biology for anti-inflammatory and matrix-protective hypotheses."
        ),
    },
    {
        "name": "Quercetin",
        "pubchem_cid": "5280343",
        "molecular_formula": "C15H10O7",
        "molecular_weight": 302.23,
        "smiles": "C1=CC(=C(C=C1C2=C(C(=O)C3=C(C=C(C=C3O2)O)O)O)O)O",
        "inchi_key": "REFJWTPEDVJJIY-UHFFFAOYSA-N",
        "logp": 1.5,
        "hbd": 5,
        "hba": 7,
        "tpsa": 131.0,
        "rotatable_bonds": 1,
        "sdf_filename": "Quercetin.sdf",
        "description": (
            "Dietary flavonol widely distributed in fruits and vegetables; "
            "evaluated for potential modulation of cytokine and senescence pathways in IVDD."
        ),
    },
    {
        "name": "Resveratrol",
        "pubchem_cid": "445154",
        "molecular_formula": "C14H12O3",
        "molecular_weight": 228.24,
        "smiles": "C1=CC(=CC=C1/C=C/C2=CC(=CC(=C2)O)O)O",
        "inchi_key": "LUKBXSAWLPMMSZ-OWOJBTEDSA-N",
        "logp": 3.1,
        "hbd": 3,
        "hba": 3,
        "tpsa": 60.7,
        "rotatable_bonds": 2,
        "sdf_filename": "Resveratol.sdf",
        "description": (
            "Stilbenoid polyphenol found in grape skin and berries; "
            "studied in relation to SIRT1 signaling and nucleus pulposus cell homeostasis."
        ),
    },
    {
        "name": "Melatonin",
        "pubchem_cid": "896",
        "molecular_formula": "C13H16N2O2",
        "molecular_weight": 232.28,
        "smiles": "CC(=O)NCCC1=CNC2=C1C=C(C=C2)OC",
        "inchi_key": "DRLFYHBNDNKZMJ-UHFFFAOYSA-N",
        "logp": 1.6,
        "hbd": 2,
        "hba": 2,
        "tpsa": 54.1,
        "rotatable_bonds": 4,
        "sdf_filename": "Melatonin.sdf",
        "description": (
            "Endogenous indoleamine neurohormone and dietary nutraceutical; "
            "investigated for oxidative-stress and circadian/inflammatory regulation in disc cells."
        ),
    },
    {
        "name": "Baicalein",
        "pubchem_cid": "5281605",
        "molecular_formula": "C15H10O5",
        "molecular_weight": 270.24,
        "smiles": "C1=CC=C(C=C1)C2=CC(=O)C3=C(O2)C=C(C(=C3O)O)O",
        "inchi_key": "FXNFHKDSAJNACK-UHFFFAOYSA-N",
        "logp": 1.7,
        "hbd": 3,
        "hba": 5,
        "tpsa": 90.9,
        "rotatable_bonds": 1,
        "sdf_filename": "Baicalein.sdf",
        "description": (
            "Trihydroxyflavone isolated from Scutellaria baicalensis roots; "
            "assessed for candidate interactions with catabolic and inflammatory mediators."
        ),
    },
]


REFERENCE_PROTEINS: List[Dict[str, object]] = [
    {
        "gene_symbol": "ADAMTS5",
        "protein_name": "A disintegrin and metalloproteinase with thrombospondin motifs 5",
        "uniprot_id": "Q9UNA0",
        "pdb_id": "6YJM",
        "functional_category": "ECM Degradation",
        "description": "Major aggrecanase responsible for proteolytic cleavage of aggrecan in degenerating intervertebral disc extracellular matrix.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "MMP7",
        "protein_name": "Matrilysin (Matrix metalloproteinase-7)",
        "uniprot_id": "P09237",
        "pdb_id": "7WXX",
        "functional_category": "ECM Degradation",
        "description": "Zinc-dependent endopeptidase involved in extracellular matrix turnover and proteoglycan cleavage in disc tissue.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "MMP13",
        "protein_name": "Collagenase 3 (Matrix metalloproteinase-13)",
        "uniprot_id": "P45452",
        "pdb_id": "2OW9",
        "functional_category": "ECM Degradation",
        "description": "Interstitial collagenase that preferentially cleaves type II collagen, accelerating annulus fibrosus and nucleus pulposus breakdown.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "TNF",
        "protein_name": "Tumor necrosis factor (TNF-alpha)",
        "uniprot_id": "P01375",
        "pdb_id": "2AZ5",
        "functional_category": "Inflammatory Cytokine",
        "description": "Pro-inflammatory cytokine driving NF-kappa B activation, matrix metalloproteinase upregulation, and nociceptive sensitization in IVDD.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "IL6",
        "protein_name": "Interleukin-6",
        "uniprot_id": "P05231",
        "pdb_id": "1ALU",
        "functional_category": "Inflammatory Cytokine",
        "description": "Pleiotropic cytokine mediating inflammatory amplification and STAT3 signaling within degenerated intervertebral discs.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "IL1B",
        "protein_name": "Interleukin-1 beta",
        "uniprot_id": "P01584",
        "pdb_id": "8C3U",
        "functional_category": "Inflammatory Cytokine",
        "description": "Canonical inflammasome-processed cytokine stimulating catabolic enzymes (MMPs, ADAMTS) and suppressing matrix synthesis.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "IKBKB",
        "protein_name": "Inhibitor of nuclear factor kappa-B kinase subunit beta (IKKβ)",
        "uniprot_id": "O14920",
        "pdb_id": "4KIK",
        "functional_category": "NF-kappa B Signaling",
        "description": "Catalytic kinase subunit of the IKK complex (IKKβ) phosphorylating IkappaB to activate canonical NF-kappa B transcription.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "NLRP3",
        "protein_name": "NACHT, LRR and PYD domains-containing protein 3",
        "uniprot_id": "Q96P20",
        "pdb_id": "9HG4",
        "functional_category": "Inflammasome & Pyroptosis",
        "description": "Intracellular sensor forming the NLRP3 inflammasome to activate caspase-1 and IL-1beta maturation in disc degeneration.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "HIF1A",
        "protein_name": "Hypoxia-inducible factor 1-alpha",
        "uniprot_id": "Q16665",
        "pdb_id": "4H6J",
        "functional_category": "Hypoxia & Metabolism",
        "description": "Master transcriptional regulator adapting avascular nucleus pulposus cells to chronic hypoxic microenvironments.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "SIRT1",
        "protein_name": "NAD-dependent protein deacetylase sirtuin-1",
        "uniprot_id": "Q96EB6",
        "pdb_id": "4I5I",
        "functional_category": "Stress Response & Senescence",
        "description": "NAD+-dependent deacetylase regulating cellular senescence, autophagy, and anti-inflammatory homeostasis in disc cells.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "SOX9",
        "protein_name": "Transcription factor SOX-9",
        "uniprot_id": "P48436",
        "pdb_id": "4EUW",
        "functional_category": "ECM Synthesis & Chondrogenesis",
        "description": "Key transcription factor promoting expression of chondrogenic matrix genes COL2A1 and ACAN in healthy disc cells.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "STAT3",
        "protein_name": "Signal transducer and activator of transcription 3",
        "uniprot_id": "P40763",
        "pdb_id": "6NJS",
        "functional_category": "JAK-STAT Signaling",
        "description": "Signal transducer and transcription activator linking IL-6 family cytokine signals to inflammatory and survival gene programs.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "COL2A1",
        "protein_name": "Collagen alpha-1(II) chain",
        "uniprot_id": "P02458",
        "pdb_id": "5NIR",
        "functional_category": "Structural ECM",
        "description": "Principal fibrillar collagen of the nucleus pulposus and inner annulus fibrosus providing tensile integrity.",
        "evidence_source": "Reference Literature / UniProt",
    },
    {
        "gene_symbol": "ACAN",
        "protein_name": "Aggrecan core protein",
        "uniprot_id": "P16112",
        "pdb_id": "9DFF",
        "functional_category": "Structural ECM",
        "description": "Major aggregating proteoglycan maintaining disc hydration and compressive load-bearing capacity.",
        "evidence_source": "Reference Literature / UniProt",
    },
]


def _sync_reference_csvs(compounds_data: List[Dict[str, object]], proteins_data: List[Dict[str, object]]) -> None:
    """Populate datasets/processed/compounds.csv and proteins.csv when empty."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    compounds_csv = PROCESSED_DIR / "compounds.csv"
    if not compounds_csv.exists() or compounds_csv.stat().st_size == 0:
        fieldnames = [
            "name",
            "pubchem_cid",
            "molecular_formula",
            "molecular_weight",
            "smiles",
            "inchi_key",
            "logp",
            "hbd",
            "hba",
            "tpsa",
            "rotatable_bonds",
            "sdf_filename",
            "data_origin",
        ]
        with compounds_csv.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            for item in compounds_data:
                row = {k: item.get(k, "") for k in fieldnames}
                row["data_origin"] = "reference"
                writer.writerow(row)

    proteins_csv = PROCESSED_DIR / "proteins.csv"
    if not proteins_csv.exists() or proteins_csv.stat().st_size == 0:
        fieldnames = [
            "gene_symbol",
            "protein_name",
            "uniprot_id",
            "pdb_id",
            "functional_category",
            "organism",
            "evidence_source",
            "data_origin",
        ]
        with proteins_csv.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fieldnames)
            writer.writeheader()
            for item in proteins_data:
                row = {k: item.get(k, "") for k in fieldnames}
                row["organism"] = "Homo sapiens"
                row["data_origin"] = "reference"
                writer.writerow(row)


def seed_reference_data(db: Session) -> None:
    """Seed the 5 nutraceutical compounds and 14 IVDD proteins if not already present.

    Never seeds fabricated docking, PPI, hub gene, GO, or KEGG results.
    """
    _sync_reference_csvs(REFERENCE_COMPOUNDS, REFERENCE_PROTEINS)

    for c_data in REFERENCE_COMPOUNDS:
        existing = db.query(Compound).filter(Compound.name == c_data["name"]).first()
        sdf_name = str(c_data.get("sdf_filename") or "")
        sdf_path = COMPOUNDS_DIR / sdf_name if sdf_name else None
        svg = generate_structure_svg(sdf_path) if sdf_path else None
        rdkit_props = extract_rdkit_properties(sdf_path) if sdf_path else None

        merged = dict(c_data)
        if rdkit_props:
            merged.update(rdkit_props)

        if existing is None:
            db.add(
                Compound(
                    name=merged["name"],
                    pubchem_cid=merged.get("pubchem_cid"),
                    molecular_formula=merged.get("molecular_formula"),
                    molecular_weight=merged.get("molecular_weight"),
                    smiles=merged.get("smiles"),
                    inchi_key=merged.get("inchi_key"),
                    logp=merged.get("logp"),
                    hbd=merged.get("hbd"),
                    hba=merged.get("hba"),
                    tpsa=merged.get("tpsa"),
                    rotatable_bonds=merged.get("rotatable_bonds"),
                    sdf_filename=merged.get("sdf_filename"),
                    structure_svg=svg,
                    description=merged.get("description"),
                    data_origin="reference",
                )
            )
        elif not existing.structure_svg and svg:
            existing.structure_svg = svg

    for p_data in REFERENCE_PROTEINS:
        existing = db.query(Protein).filter(Protein.gene_symbol == p_data["gene_symbol"]).first()
        if existing is None:
            db.add(
                Protein(
                    gene_symbol=p_data["gene_symbol"],
                    protein_name=p_data["protein_name"],
                    uniprot_id=p_data.get("uniprot_id"),
                    pdb_id=p_data.get("pdb_id"),
                    functional_category=p_data.get("functional_category"),
                    description=p_data.get("description"),
                    organism="Homo sapiens",
                    evidence_source=p_data.get("evidence_source"),
                    data_origin="reference",
                )
            )

    db.commit()
