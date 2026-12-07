"""Pydantic response and request schemas for DiscDockNet."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class CompoundTargetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    compound_name: str
    gene_symbol: str
    interaction_type: Optional[str] = None
    confidence_score: Optional[float] = None
    activity_type: Optional[str] = None
    activity_value: Optional[float] = None
    activity_units: Optional[str] = None
    assay_id: Optional[str] = None
    pmid: Optional[str] = None
    source_record_id: Optional[str] = None
    evidence_source: str


class CompoundOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    pubchem_cid: Optional[str] = None
    molecular_formula: Optional[str] = None
    molecular_weight: Optional[float] = None
    smiles: Optional[str] = None
    inchi_key: Optional[str] = None
    logp: Optional[float] = None
    hbd: Optional[int] = None
    hba: Optional[int] = None
    tpsa: Optional[float] = None
    rotatable_bonds: Optional[int] = None
    sdf_filename: Optional[str] = None
    structure_svg: Optional[str] = None
    description: Optional[str] = None
    data_origin: str
    associated_targets: List[CompoundTargetOut] = []


class ProteinOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gene_symbol: str
    protein_name: str
    uniprot_id: Optional[str] = None
    ensembl_id: Optional[str] = None
    pdb_id: Optional[str] = None
    description: Optional[str] = None
    functional_category: Optional[str] = None
    organism: str
    ivdd_association_score: Optional[float] = None
    evidence_source: Optional[str] = None
    data_origin: str


class DockingResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    compound_name: str
    target_gene: str
    target_protein: Optional[str] = None
    pdb_id: Optional[str] = None
    docking_software: str
    binding_energy: Optional[float] = None
    rmsd: Optional[float] = None
    rmsd_lb: Optional[float] = None
    rmsd_ub: Optional[float] = None
    inhibition_constant_ki: Optional[str] = None
    hydrogen_bonds: Optional[str] = None
    hydrogen_bond_count: Optional[int] = None
    interacting_residues: Optional[str] = None
    interaction_details: Optional[str] = None
    grid_center: Optional[str] = None
    grid_size: Optional[str] = None
    run_number: Optional[int] = None
    status: str


class DockingSummaryOut(BaseModel):
    total_records: int
    docking_performed: bool
    status_counts: Dict[str, int] = {}
    status_message: str
    results: List[DockingResultOut]


class ProteinInteractionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    protein_a: str
    protein_b: str
    combined_score: Optional[float] = None
    experimental_score: Optional[float] = None
    database_score: Optional[float] = None
    textmining_score: Optional[float] = None
    coexpression_score: Optional[float] = None
    interaction_source: str


class PPINetworkNode(BaseModel):
    id: str
    label: str
    protein_name: Optional[str] = None
    pdb_id: Optional[str] = None
    functional_category: Optional[str] = None
    degree: int = 0
    is_hub: bool = False
    hub_rank: Optional[int] = None


class PPINetworkEdge(BaseModel):
    id: str
    source: str
    target: str
    combined_score: Optional[float] = None
    experimental_score: Optional[float] = None
    database_score: Optional[float] = None
    textmining_score: Optional[float] = None
    coexpression_score: Optional[float] = None
    interaction_source: str


class PPINetworkOut(BaseModel):
    has_data: bool
    status_message: str
    node_count: int
    edge_count: int
    nodes: List[PPINetworkNode]
    edges: List[PPINetworkEdge]


class HubGeneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    gene_symbol: str
    protein_name: Optional[str] = None
    ranking: int
    centrality_score: float
    algorithm: str
    degree: Optional[float] = None
    betweenness: Optional[float] = None
    closeness: Optional[float] = None
    mcc_score: Optional[float] = None


class HubGenesResponseOut(BaseModel):
    has_data: bool
    status_message: str
    total_records: int
    results: List[HubGeneOut]


class GOResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category: str
    term_id: str
    term_name: str
    gene_count: int
    gene_ratio: Optional[str] = None
    background_ratio: Optional[str] = None
    p_value: float
    fdr: Optional[float] = None
    fold_enrichment: Optional[float] = None
    genes: Optional[str] = None
    is_significant: bool = False
    source: str


class GOResponseOut(BaseModel):
    has_data: bool
    status_message: str
    total_records: int
    significant_count: int = 0
    counts_by_category: Dict[str, int]
    results: List[GOResultOut]


class KEGGResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    pathway_id: str
    pathway_name: str
    category: Optional[str] = None
    gene_count: int
    gene_ratio: Optional[str] = None
    background_ratio: Optional[str] = None
    p_value: float
    fdr: Optional[float] = None
    fold_enrichment: Optional[float] = None
    genes: Optional[str] = None
    is_significant: bool
    source: str


class ReferencePathwayInfo(BaseModel):
    pathway_id: str
    pathway_name: str
    relevance_note: str
    status: str


class KEGGResponseOut(BaseModel):
    has_data: bool
    status_message: str
    total_records: int
    significant_count: int
    results: List[KEGGResultOut]
    reference_categories: List[ReferencePathwayInfo]


class DatasetUploadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_type: str
    original_filename: str
    stored_filename: str
    stored_path: str
    file_format: str
    source: str
    uploaded_at: datetime
    row_count: int
    replace_mode: str
    notes: Optional[str] = None


class UploadResponseOut(BaseModel):
    message: str
    upload: DatasetUploadOut
    imported_rows: int
    warnings: List[str] = []


class DashboardStatsOut(BaseModel):
    project_title: str
    project_description: str
    compounds_count: int
    proteins_count: int
    compound_target_count: int
    docking_records_count: int
    docking_status_counts: Dict[str, int] = {}
    ppi_edges_count: int
    hub_genes_count: int
    go_terms_count: int
    significant_go_terms_count: int = 0
    kegg_pathways_count: int
    significant_pathways_count: int
    docking_performed: bool
    ppi_imported: bool
    hub_genes_imported: bool
    go_imported: bool
    kegg_imported: bool
    recent_uploads: List[DatasetUploadOut]
    compounds_overview: List[Dict[str, Any]]
    proteins_by_category: List[Dict[str, Any]]


class SearchResponseOut(BaseModel):
    query: str
    compounds: List[CompoundOut]
    proteins: List[ProteinOut]
    docking_results: List[DockingResultOut]
    hub_genes: List[HubGeneOut]
    go_results: List[GOResultOut]
    kegg_results: List[KEGGResultOut]



class AssistantHistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)


class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    history: List[AssistantHistoryMessage] = []

    @field_validator("message")
    @classmethod
    def strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Question message cannot be empty.")
        return cleaned


class AssistantSourceItem(BaseModel):
    module: str
    label: str
    record_count: int
    provenance: str


class AssistantStatusOut(BaseModel):
    provider: str
    model: str
    configured: bool
    api_key_env_var: str
    status_message: str
    suggested_questions: List[str]
    dataset_counts: Dict[str, int]


class AssistantChatResponse(BaseModel):
    answer: str
    mode: Literal["llm", "db_fallback_unconfigured", "db_fallback_error"]
    provider: str
    model: str
    configured: bool
    error: Optional[str] = None
    sources: List[AssistantSourceItem] = []
    disclaimer: str
