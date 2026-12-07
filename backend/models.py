"""SQLAlchemy ORM models for DiscDockNet."""

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from database import Base


def utc_now():
    return datetime.now(timezone.utc)


class DatasetUpload(Base):
    """Tracks every imported dataset file, preserving source, filename, and timestamp."""

    __tablename__ = "dataset_uploads"

    id = Column(Integer, primary_key=True, index=True)
    dataset_type = Column(String(64), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    stored_path = Column(String(512), nullable=False)
    file_format = Column(String(16), nullable=False)
    source = Column(String(255), nullable=False, default="User Upload")
    uploaded_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    row_count = Column(Integer, nullable=False, default=0)
    replace_mode = Column(String(32), nullable=False, default="replace")
    notes = Column(Text, nullable=True)


class Compound(Base):
    """Nutraceutical compounds investigated in DiscDockNet."""

    __tablename__ = "compounds"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(128), unique=True, nullable=False, index=True)
    pubchem_cid = Column(String(32), nullable=True, index=True)
    molecular_formula = Column(String(64), nullable=True)
    molecular_weight = Column(Float, nullable=True)
    smiles = Column(Text, nullable=True)
    inchi_key = Column(String(64), nullable=True)
    logp = Column(Float, nullable=True)
    hbd = Column(Integer, nullable=True)
    hba = Column(Integer, nullable=True)
    tpsa = Column(Float, nullable=True)
    rotatable_bonds = Column(Integer, nullable=True)
    sdf_filename = Column(String(255), nullable=True)
    structure_svg = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    data_origin = Column(String(64), nullable=False, default="reference")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    docking_results = relationship("DockingResult", back_populates="compound")
    target_links = relationship("CompoundTarget", back_populates="compound")


class Protein(Base):
    """IVDD-associated proteins and reference structural metadata."""

    __tablename__ = "proteins"

    id = Column(Integer, primary_key=True, index=True)
    gene_symbol = Column(String(64), unique=True, nullable=False, index=True)
    protein_name = Column(String(255), nullable=False)
    uniprot_id = Column(String(32), nullable=True, index=True)
    ensembl_id = Column(String(64), nullable=True)
    pdb_id = Column(String(32), nullable=True, index=True)
    description = Column(Text, nullable=True)
    functional_category = Column(String(128), nullable=True)
    organism = Column(String(128), nullable=False, default="Homo sapiens")
    ivdd_association_score = Column(Float, nullable=True)
    evidence_source = Column(String(255), nullable=True)
    data_origin = Column(String(64), nullable=False, default="reference")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    docking_results = relationship("DockingResult", back_populates="protein")
    compound_links = relationship("CompoundTarget", back_populates="protein")


class CompoundTarget(Base):
    """Imported compound-target associations (empty until dataset imported)."""

    __tablename__ = "compound_targets"

    id = Column(Integer, primary_key=True, index=True)
    compound_id = Column(Integer, ForeignKey("compounds.id"), nullable=True)
    protein_id = Column(Integer, ForeignKey("proteins.id"), nullable=True)
    compound_name = Column(String(128), nullable=False, index=True)
    gene_symbol = Column(String(64), nullable=False, index=True)
    interaction_type = Column(String(128), nullable=True)
    confidence_score = Column(Float, nullable=True)
    activity_type = Column(String(32), nullable=True, index=True)
    activity_value = Column(Float, nullable=True)
    activity_units = Column(String(32), nullable=True)
    assay_id = Column(String(64), nullable=True, index=True)
    pmid = Column(String(32), nullable=True, index=True)
    source_record_id = Column(String(128), nullable=True, index=True)
    evidence_source = Column(String(255), nullable=False, default="Imported")
    dataset_upload_id = Column(Integer, ForeignKey("dataset_uploads.id"), nullable=True)

    compound = relationship("Compound", back_populates="target_links")
    protein = relationship("Protein", back_populates="compound_links")


class DockingResult(Base):
    """Molecular docking results (AutoDock 4.2.6 / compatible imports only)."""

    __tablename__ = "docking_results"

    id = Column(Integer, primary_key=True, index=True)
    compound_id = Column(Integer, ForeignKey("compounds.id"), nullable=True)
    protein_id = Column(Integer, ForeignKey("proteins.id"), nullable=True)
    compound_name = Column(String(128), nullable=False, index=True)
    target_gene = Column(String(64), nullable=False, index=True)
    target_protein = Column(String(255), nullable=True)
    pdb_id = Column(String(32), nullable=True)
    docking_software = Column(String(64), nullable=False, default="AutoDock 4.2.6")
    binding_energy = Column(Float, nullable=True)
    rmsd = Column(Float, nullable=True)
    rmsd_lb = Column(Float, nullable=True)
    rmsd_ub = Column(Float, nullable=True)
    inhibition_constant_ki = Column(String(64), nullable=True)
    hydrogen_bonds = Column(Text, nullable=True)
    hydrogen_bond_count = Column(Integer, nullable=True)
    interacting_residues = Column(Text, nullable=True)
    interaction_details = Column(Text, nullable=True)
    grid_center = Column(String(128), nullable=True)
    grid_size = Column(String(128), nullable=True)
    run_number = Column(Integer, nullable=True)
    status = Column(String(32), nullable=False, default="completed")
    dataset_upload_id = Column(Integer, ForeignKey("dataset_uploads.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    compound = relationship("Compound", back_populates="docking_results")
    protein = relationship("Protein", back_populates="docking_results")


class ProteinInteraction(Base):
    """Protein-protein interaction edges (STRING / Cytoscape imports)."""

    __tablename__ = "protein_interactions"

    id = Column(Integer, primary_key=True, index=True)
    protein_a = Column(String(64), nullable=False, index=True)
    protein_b = Column(String(64), nullable=False, index=True)
    combined_score = Column(Float, nullable=True)
    experimental_score = Column(Float, nullable=True)
    database_score = Column(Float, nullable=True)
    textmining_score = Column(Float, nullable=True)
    coexpression_score = Column(Float, nullable=True)
    interaction_source = Column(String(128), nullable=False, default="STRING")
    dataset_upload_id = Column(Integer, ForeignKey("dataset_uploads.id"), nullable=True)


class HubGene(Base):
    """Hub gene rankings imported from Cytoscape / cytoHubba."""

    __tablename__ = "hub_genes"

    id = Column(Integer, primary_key=True, index=True)
    gene_symbol = Column(String(64), nullable=False, index=True)
    protein_name = Column(String(255), nullable=True)
    ranking = Column(Integer, nullable=False)
    centrality_score = Column(Float, nullable=False)
    algorithm = Column(String(64), nullable=False, default="MCC")
    degree = Column(Float, nullable=True)
    betweenness = Column(Float, nullable=True)
    closeness = Column(Float, nullable=True)
    mcc_score = Column(Float, nullable=True)
    dataset_upload_id = Column(Integer, ForeignKey("dataset_uploads.id"), nullable=True)


class GOResult(Base):
    """Gene Ontology enrichment results (BP, MF, CC)."""

    __tablename__ = "go_results"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(32), nullable=False, index=True)  # BP, MF, CC
    term_id = Column(String(64), nullable=False, index=True)
    term_name = Column(String(255), nullable=False)
    gene_count = Column(Integer, nullable=False)
    gene_ratio = Column(String(64), nullable=True)
    background_ratio = Column(String(64), nullable=True)
    p_value = Column(Float, nullable=False)
    fdr = Column(Float, nullable=True)
    fold_enrichment = Column(Float, nullable=True)
    genes = Column(Text, nullable=True)
    is_significant = Column(Boolean, nullable=False, default=False)
    source = Column(String(128), nullable=False, default="Imported")
    dataset_upload_id = Column(Integer, ForeignKey("dataset_uploads.id"), nullable=True)


class KEGGResult(Base):
    """KEGG pathway enrichment results."""

    __tablename__ = "kegg_results"

    id = Column(Integer, primary_key=True, index=True)
    pathway_id = Column(String(64), nullable=False, index=True)
    pathway_name = Column(String(255), nullable=False)
    category = Column(String(128), nullable=True)
    gene_count = Column(Integer, nullable=False)
    gene_ratio = Column(String(64), nullable=True)
    background_ratio = Column(String(64), nullable=True)
    p_value = Column(Float, nullable=False)
    fdr = Column(Float, nullable=True)
    fold_enrichment = Column(Float, nullable=True)
    genes = Column(Text, nullable=True)
    is_significant = Column(Boolean, nullable=False, default=False)
    source = Column(String(128), nullable=False, default="Imported")
    dataset_upload_id = Column(Integer, ForeignKey("dataset_uploads.id"), nullable=True)
