# DiscDockNet

**DiscDockNet: Integrated Molecular Docking and Network-Based Analysis Reveals Multitarget Interaction Patterns of Nutraceutical Compounds in Intervertebral Disc Degeneration**

DiscDockNet is a full-stack bioinformatics research platform for organizing, validating, analyzing, and explaining pre-computed molecular docking results, curated experimental compound–target associations, protein–protein interaction (PPI) networks, hub gene centrality rankings, Gene Ontology (GO) enrichment, and KEGG pathway enrichment across **5 nutraceutical compounds** and **14 human Intervertebral Disc Degeneration (IVDD)–associated protein targets**.

> [!IMPORTANT]
> **Scientific & Functional Scope:** DiscDockNet **visualizes, validates, and manages previously generated AutoDock 4.2.6 docking results**—it does **not** dynamically run molecular docking simulations through the web interface. Docking binding energies ($\Delta G$, kcal/mol) and docking-derived inhibition constant estimates ($K_i$) are *in silico* computational estimates rather than experimentally measured affinities or clinical efficacy evidence.

---

## 1. Project Overview & Objectives

Nutraceutical polyphenols and indoleamines often exhibit multi-target pharmacology rather than single-target specificity. DiscDockNet brings structural, network, and functional evidence into one reproducible workspace with strict data-provenance rules:

- **Strict Evidence Separation:** Never mixes computational docking energies with experimentally measured `IC50`/`EC50` values, qualitative covalent-binding records, or database confidence scores.
- **No Fabricated Results:** Analysis tables stay empty (`pending` state) until authentic CSV/TSV/JSON files are imported and logged in `dataset_uploads`.
- **Reproducible Provenance:** Preserves every uploaded file on disk (`datasets/uploads/`) with timestamps, original filenames, and source metadata, and exports CSV/PDF summaries directly from SQLite.
- **Tutor-Style Scientific Assistant:** Answers researcher questions dynamically from live SQLite records and performs verified Python numerical calculations for docking, enrichment, PPI network, and statistical formulas.

---

## 2. Research Background

Intervertebral disc degeneration (IVDD) involves progressive breakdown of the spinal disc's nucleus pulposus and annulus fibrosus driven by extracellular matrix (ECM) catabolism (collagen type II and aggrecan degradation), chronic cytokine and inflammasome signaling, oxidative/hypoxic stress, and cellular senescence.

DiscDockNet investigates multi-target hypotheses across **5 reference nutraceuticals** and **14 human IVDD-associated proteins**:

| Domain | Entities in Reference Catalog |
|---|---|
| **Nutraceutical Compounds (5)** | **Curcumin** (`CID: 969516`), **Quercetin** (`CID: 5280343`), **Resveratrol** (`CID: 445154`), **Melatonin** (`CID: 896`), **Baicalein** (`CID: 5281605`) |
| **ECM Synthesis & Structural Matrix (2)** | `COL2A1` (`5NIR`), `ACAN` (`9DFF`) |
| **ECM Degradation Proteases (3)** | `MMP13` (`2OW9`), `MMP7` (`7WXX`), `ADAMTS5` (`6YJM`) |
| **Inflammatory & NF-κB / Inflammasome Signaling (5)** | `TNF` (`2AZ5`), `IL6` (`1ALU`), `IL1B` (`8C3U`), `IKBKB` (`4KIK`), `NLRP3` (`9HG4`) |
| **Stress Response, Hypoxia, Chondrogenesis & JAK-STAT (4)** | `SIRT1` (`4I5I`), `HIF1A` (`4H6J`), `SOX9` (`4EUW`), `STAT3` (`6NJS`) |

---

## 3. Key Features & Modules

Sidebar navigation organizes the workspace into three sections ([App.jsx](frontend/src/App.jsx)):

### Overview
- **Research Dashboard (`#/dashboard`):** Live metric cards (`5` compounds, `14` targets, imported docking/PPI/hub/pathway counts), Recharts physicochemical and target-category charts, 5-stage research workflow tracker, and dataset upload audit history.
- **Research Assistant (`#/assistant`):** Conversational AI scientific tutor powered by live SQLite context retrieval, optional Google Gemini API synthesis, and an integrated **Scientific Formula & Calculation Engine** supporting:
  - **Molecular Docking:** $\Delta G = RT \ln(K_i)$, $K_i = \exp(\Delta G / RT)$, and concentration unit conversions (`M`, `mM`, `µM`, `nM`).
  - **GO & KEGG Enrichment:** Hypergeometric distribution, over-representation analysis (ORA) p-value calculation, and Benjamini–Hochberg FDR correction.
  - **PPI Network Metrics:** Degree, betweenness, and closeness centralities, network density, and local clustering coefficient.
  - **Statistics:** Sample mean, standard deviation, classical probability, and statistical significance vs. biological importance.
  - Supports multi-turn follow-ups (*"Why do we use this formula?"*, *"Where did this number come from?"*, *"Can you explain it more simply?"*, *"Can you solve another example?"*), missing/invalid input validation, and database-grounded fallback explanations when no LLM key is configured.

### Research Modules
- **Compound Explorer (`#/compounds`):** Compound search, PubChem CID, formula, MW, SMILES, Lipinski/ADME properties, 2D SVG structures generated from `.sdf` files, and an **Associated Target Proteins** table displaying experimental activity (`IC50`, `EC50`), interaction type, confidence score (kept separate as `-` when absent), evidence source, `Assay ID`, `PMID`, and `Source Record ID`.
- **Protein Targets (`#/proteins`):** Filterable catalog of all 14 human IVDD proteins with UniProt IDs, RCSB PDB IDs, functional categories, and Open Targets / DisGeNET CSV import support.
- **Molecular Docking (`#/docking`):** Displays pre-computed AutoDock 4.2.6 binding energies (`kcal/mol`), RMSD, hydrogen bond counts, and interacting residues, filterable by compound or protein.
- **PPI Network (`#/ppi`):** Interactive Cytoscape.js network visualization with zoom/pan, node inspection, neighbor highlighting, confidence score threshold filtering, and STRING channel breakdowns.
- **Hub Gene Analysis (`#/hubs`):** Ranked central proteins from Cytoscape/cytoHubba (`Consensus`, `MCC`, `Degree`, `Betweenness`, `Closeness`) with comparative bar charts.
- **GO Enrichment (`#/go`):** Tabbed Biological Process (`BP`), Molecular Function (`MF`), and Cellular Component (`CC`) enrichment browser with significance filtering and `-log10(P-Value)` charts.
- **KEGG Pathways (`#/kegg`):** Reference IVDD signaling pathway cards alongside imported KEGG enrichment tables, gene lists, p-values, and FDR filtering.

### Data Management
- **Data Workspace (`#/workspace`):** Schema-validated CSV/TSV/JSON uploader supporting non-destructive `append`, compound-scoped `replace_uploaded` (for compound–target associations), and full `replace` modes, integrated **Global Search** (`#/search`), and **Reports** (`#/reports`) for module CSV downloads and compiled `ReportLab` PDF research summaries.

---

## 4. Technology Stack

| Layer | Technologies Used |
|---|---|
| **Frontend** | React `18.3.1`, Vite `6.0.5`, Cytoscape.js `3.30.4`, Recharts `2.13.3`, Lucide React `0.468.0`, custom Navy/Teal CSS ([app.css](frontend/src/styles/app.css)) |
| **Backend** | Python `3.13`, FastAPI (`>=0.115.0`), Uvicorn (`>=0.32.0`), SQLAlchemy (`>=2.0.35`), Pydantic (`>=2.9.0`), Pandas (`>=2.2.0`), NumPy (`>=2.0.0`), ReportLab (`>=4.2.0`), `httpx`, `python-dotenv` |
| **Database** | SQLite (`backend/discdocknet.db`, auto-initialized and migrated via [init_db.py](backend/init_db.py)) |
| **AI & Scientific Math** | Modular LLM provider layer ([llm_provider.py](backend/services/llm_provider.py)) using Google Gemini REST API (`gemini-3.5-flash-lite` default + `gemini-flash-lite-latest` fallback on `503`/transient errors) + deterministic Python (`math`, `statistics`) formula calculator |
| **Testing & Cheminformatics** | `pytest` (`test_api.py`, `test_assistant.py`, `test_formulas.py`; `scipy` used in hypergeometric test verification), optional `RDKit` for compound SVG depiction with pure-Python V2000 SDF fallback ([sdf_parser.py](backend/services/sdf_parser.py)) |

---

## 5. System Architecture

```mermaid
flowchart TB
    User["Researcher Browser"] --> UI["React + Vite Frontend (frontend/src)"]
    UI -->|"REST /api requests via api.js"| API["FastAPI Application (backend/main.py)"]

    subgraph Backend["FastAPI Backend (d:/DiscDockNet/backend)"]
        API --> CoreRoutes["Domain Routers (compounds, proteins, docking, network, enrichment, system_routes)"]
        API --> AssistantRoute["Assistant Router (/api/assistant/status, /api/assistant/chat)"]

        CoreRoutes --> ImportSvc["CSV/TSV/JSON Validator & Importer (import_service.py)"]
        CoreRoutes --> ReportSvc["CSV & ReportLab PDF Exporter (report_service.py)"]

        AssistantRoute --> Service["Chatbot Orchestrator (chatbot_service.py)"]
        Service --> Retrieval["Dynamic SQLite Context Retriever (chatbot_retrieval.py)"]
        Service --> Formulas["Formula Parser & Python Calculator (formula_assistant.py / formula_calculator.py)"]
        Service --> Prompt["Scientific Guardrail Prompt Builder (chatbot_prompt.py)"]
        Service --> LLM["Modular LLM Provider (llm_provider.py)"]
    end

    ImportSvc --> DB[("SQLite Database: discdocknet.db")]
    ImportSvc --> Uploads[("Preserved Files: datasets/uploads/")]
    CoreRoutes --> DB
    ReportSvc --> DB
    Retrieval --> DB
    Formulas --> DB
    LLM -->|"Optional Server-Side HTTPS (GEMINI_API_KEY)"| Gemini["Google Gemini REST API"]
```

### Repository Structure

```text
DiscDockNet/
├── backend/
│   ├── .env.example                 # Template for LLM environment variables (no secrets)
│   ├── main.py                      # FastAPI entry point, CORS middleware, lifespan init
│   ├── database.py                  # SQLAlchemy engine & discdocknet.db path configuration
│   ├── models.py                    # ORM models (compounds, proteins, docking, PPI, hubs, GO, KEGG, etc.)
│   ├── schemas.py                   # Pydantic request/response schemas
│   ├── init_db.py                   # Table creation, idempotent migrations, reference seeding
│   ├── requirements.txt             # Python dependencies
│   ├── routes/
│   │   ├── assistant.py             # /api/assistant/status & /api/assistant/chat
│   │   ├── compounds.py             # /api/compounds endpoints
│   │   ├── proteins.py              # /api/proteins endpoints
│   │   ├── docking.py               # /api/docking endpoints
│   │   ├── network.py               # /api/ppi & /api/hub-genes endpoints
│   │   ├── enrichment.py            # /api/go & /api/kegg endpoints
│   │   └── system_routes.py         # /api/dashboard, /api/search, uploads, CSV/PDF reports
│   ├── services/
│   │   ├── seed_data.py             # Seeds only the 5 reference compounds & 14 proteins
│   │   ├── sdf_parser.py            # RDKit / V2000 SDF parser & SVG renderer
│   │   ├── import_service.py        # Schema-validated dataset ingestion & deduplication
│   │   ├── report_service.py        # CSV & ReportLab PDF report generation
│   │   ├── chatbot_retrieval.py     # Intent/entity detection & scoped SQLite retrieval
│   │   ├── chatbot_prompt.py        # Tutor system instructions & grounded prompt builder
│   │   ├── chatbot_service.py       # Orchestrates retrieval, formulas, LLM & fallbacks
│   │   ├── llm_provider.py          # Modular Gemini REST provider with 503 retry/fallback
│   │   ├── formula_catalog.py       # Definitions for 14 docking, enrichment, PPI & stats formulas
│   │   ├── formula_calculator.py    # Deterministic Python math engine & input validation
│   │   └── formula_assistant.py     # Natural-language formula parsing & follow-up resolution
│   └── tests/
│       ├── test_api.py              # Core API, upload, migration, and export tests
│       ├── test_assistant.py        # Retrieval, fallback, Gemini MockTransport & 503 retry tests
│       └── test_formulas.py         # Formula explanations, SciPy checks & edge-case tests
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js               # Dev proxy (/api -> http://127.0.0.1:8000)
│   └── src/
│       ├── App.jsx                  # Hash routing & sidebar navigation
│       ├── components/              # DatasetUploadPanel, ModuleHeader, PpiGraph, StatusNotices
│       ├── pages/                   # 12 views (Dashboard, Assistant, Compounds, Proteins, Docking, PPI, Hubs, GO, KEGG, Workspace, Search, Reports, Landing)
│       ├── services/api.js          # REST client (VITE_API_BASE_URL || "/api")
│       └── styles/app.css           # Navy/teal application theme
├── datasets/
│   ├── raw/                         # Compound .sdf files, receptor PDB structures, raw datasets
│   ├── processed/                   # Reference CSVs (compounds.csv, proteins.csv) & docking configs
│   ├── results/                     # Pre-computed AutoDock, STRING PPI, cytoHubba, GO & KEGG CSVs
│   ├── curation/                    # Stage 3 evidence review worksheets, validator & curated import CSV
│   └── uploads/                     # Runtime preserved uploads (gitignored)
├── tools/autodock4/                 # Local AutoDock 4.2.6 / AutoGrid 4 launcher helpers
└── README.md
```

---

## 6. Research Methodology & Dataset Summary

DiscDockNet's current local curated research workspace integrates six distinct analytical layers, each preserved with explicit database provenance:

| Analysis Layer | Source / Method | Current Workspace Dataset | Notes |
|---|---|---|---|
| **Pre-Computed Molecular Docking** | AutoDock 4.2.6 WSL2 Batch (ingested via CSV, *not* executed dynamically by the web server) | **25** completed docking records across **5** validated targets (`IKBKB`, `IL1B`, `MMP13`, `NLRP3`, `SIRT1`) × 5 compounds | Remaining 9 cataloged IVDD proteins have grid-box/DPF preparation configs (`datasets/processed/docking_configs/`) without imported docking runs |
| **Curated Compound–Target Evidence** | Stage 3 manual curation from **ChEMBL** & **PubMed Central** (`datasets/curation/compound_target_import_ready.csv`) | **4** curated records (`Quercetin–MMP13` `IC50 = 8460.0 nM`; `Resveratrol–SIRT1` two `EC50` assays: `46200.0 nM` & `23600.0 nM`; `Curcumin–STAT3` qualitative covalent binding) | Represents strictly verified records imported thus far—**not** exhaustive literature evidence or proof of inactivity for unimported pairs |
| **PPI Network Analysis** | STRING v12 (*Homo sapiens*) | **69** interaction edges across catalog proteins | Combined and channel-specific STRING scores stored per edge |
| **Hub Gene Analysis** | Cytoscape / cytoHubba | **70** ranking records (`14` distinct genes × `5` algorithms: `Consensus`, `MCC`, `Degree`, `Betweenness`, `Closeness`) | Identifies central inflammatory and ECM-remodeling nodes |
| **GO Enrichment** | g:Profiler GOSt (`1,896`-gene custom annotated IVDD background) | **2,709** GO terms (`546` marked statistically significant) | Covers `BP` (`2,360`), `MF` (`217`), and `CC` (`132`) |
| **KEGG Pathway Enrichment** | g:Profiler GOSt / KEGG (`1,365`-gene annotated IVDD background) | **127** pathways (`46` marked statistically significant) | Highlights inflammatory and innate immune signaling pathways sharing IVDD targets |

### Supported Dataset Upload Formats

| Dataset Type | Accepted Formats | Required Columns (Aliases Supported) |
|---|---|---|
| **Docking** | `.csv`, `.tsv` | `compound_name`, `target_gene`, `binding_energy` |
| **PPI Network** | `.csv`, `.tsv`, `.json` | `protein_a` (`#node1`), `protein_b` (`node2`) |
| **Hub Genes** | `.csv`, `.tsv` | `gene_symbol` (`name`), `ranking` (`rank`), `centrality_score` (`score`) |
| **Gene Ontology** | `.csv`, `.tsv` | `category` (`BP`/`MF`/`CC`), `term_id`, `term_name`, `gene_count`, `p_value` |
| **KEGG Pathways** | `.csv`, `.tsv` | `pathway_id`, `pathway_name`, `gene_count`, `p_value` |
| **Compound–Target** | `.csv`, `.tsv` | `compound_name`, `gene_symbol` *(plus optional `interaction_type`, `confidence_score`, `evidence_source`, `activity_type`, `activity_value`, `activity_units`, `assay_id`, `pmid`, `source_record_id`)* |
| **Open Targets / DisGeNET** | `.csv`, `.tsv` | `gene_symbol` (`target.approvedSymbol` / `geneSymbol`) |

---

## 7. Installation & Local Execution

**Prerequisites:** Python `3.11+` (tested on Python `3.13.2`), Node.js `18+` (tested on `v22.15.0`) and `npm`.

### 1. Clone the Repository

```bash
git clone https://github.com/Detached-Fiber21/DiscDockNet.git
cd DiscDockNet
```

### 2. Backend Setup & Run (FastAPI + SQLite)

#### Windows (PowerShell)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # Optional: add GEMINI_API_KEY inside backend/.env
python init_db.py
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

#### Linux / macOS (bash / zsh)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # Optional: add GEMINI_API_KEY inside backend/.env
python init_db.py
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

- FastAPI Interactive Docs (Swagger UI): `http://127.0.0.1:8000/docs`
- Health Check: `http://127.0.0.1:8000/api/health`

> [!NOTE]
> `python init_db.py` initializes tables and seeds the **5 reference compounds** and **14 IVDD proteins** only. To populate analysis modules on a fresh database, import the CSV files from `datasets/results/` and `datasets/curation/compound_target_import_ready.csv` via **Data Workspace** (or the upload API endpoints).

### 3. Frontend Setup & Run (React + Vite)

Open a second terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

- Application URL: `http://localhost:5173` (Vite proxies `/api/*` requests to `http://127.0.0.1:8000`).
- Production frontend bundle check: `npm run build` (outputs to `frontend/dist/`).

### 4. Running the Backend Test Suite

From `backend/` with the virtual environment activated (`scipy` is required only for `tests/test_formulas.py` hypergeometric verification):

```bash
pip install scipy             # Required only if running test_formulas.py
pytest -v
```

*(Runs all `29` isolated tests across `tests/test_api.py`, `tests/test_assistant.py`, and `tests/test_formulas.py` against temporary SQLite databases without modifying `backend/discdocknet.db`.)*

---

## 8. Environment Variable Configuration

Environment variables for the AI Research Assistant are read in [llm_provider.py](backend/services/llm_provider.py) using `python-dotenv` (`backend/.env` or project-root `.env`, never overriding existing process environment variables). **Never commit `.env` files or expose keys in frontend code.**

| Variable | Side | Required | Default | Description |
|---|---|---|---|---|
| `GEMINI_API_KEY` | Backend | Optional (Required for Gemini synthesis) | *unset* | Google AI Studio API key (`x-goog-api-key` header). Note: a consumer Gemini Pro web subscription does **not** include an API key. Without this key, the assistant uses live SQLite retrieval and the Python formula engine cleanly in fallback mode. |
| `GEMINI_MODEL` | Backend | Optional | `gemini-3.5-flash-lite` | Primary Google Gemini model name passed to `generateContent`. |
| `GEMINI_FALLBACK_MODEL` | Backend | Optional | `gemini-flash-lite-latest` | Automatic fallback Gemini model attempted if the primary model hits transient `503`/`502`/`504` high-demand errors. |
| `DISCDOCKNET_LLM_PROVIDER` | Backend | Optional | `gemini` | Active LLM provider key handled by `get_llm_provider()`. |
| `VITE_API_BASE_URL` | Frontend | Optional (Required for separate-origin builds) | `/api` | Backend API base URL used by [api.js](frontend/src/services/api.js). When deploying frontend and backend on separate origins, include the `/api` suffix (e.g., `https://<backend-host>/api`). |

---

## 9. Screenshots

*Screenshots are intentionally reserved as placeholders pending capture from the live deployment.*

| Module View | Placeholder |
|---|---|
| **Research Dashboard & KPI Overview** | `[Screenshot Placeholder: Research Dashboard — KPI cards, Recharts plots, and dataset audit status]` |
| **Compound Explorer & Experimental Activity** | `[Screenshot Placeholder: Compound Explorer — 2D ligand structure and curated ChEMBL/PMC target evidence]` |
| **PPI Network & Hub Gene Rankings** | `[Screenshot Placeholder: PPI Network — Cytoscape interactome and cytoHubba consensus hub rankings]` |
| **Research Assistant & Scientific Formula Calculator** | `[Screenshot Placeholder: Research Assistant — Tutor explanation and Python-verified calculation steps]` |

*(Once captured, save images under `documentation/screenshots/` and replace the placeholders above.)*

---

## 10. API Overview

All REST endpoints are prefixed with `/api` and documented interactively at `/docs`.

| Group | Method | Endpoint | Purpose |
|---|---|---|---|
| **System** | `GET` | `/api/health` | Backend service & optional RDKit availability check |
| **System** | `GET` | `/api/dashboard` | Summary counts, docking status, compound/protein overviews, recent uploads |
| **System** | `GET` | `/api/search?q=...` | Unified global search across compounds, proteins, PDB IDs, docking, hubs, GO & KEGG |
| **Compounds** | `GET` | `/api/compounds`, `/api/compounds/search`, `/api/compounds/{compound_id}` | List, search, or retrieve compound metadata, SVG structures & target associations |
| **Proteins** | `GET` | `/api/proteins`, `/api/proteins/search`, `/api/proteins/{protein_id}` | List, filter by category, search, or retrieve IVDD target protein metadata |
| **Docking** | `GET` | `/api/docking` | Retrieve pre-computed docking results (filterable by `compound` and `protein`) |
| **Docking** | `POST` | `/api/docking/upload` | Import AutoDock-compatible docking CSV/TSV datasets |
| **Network** | `GET` | `/api/ppi`, `/api/hub-genes` | Retrieve Cytoscape PPI graph (`min_score` filter) & cytoHubba hub gene rankings |
| **Network** | `POST` | `/api/ppi/upload`, `/api/hub-genes/upload` | Import STRING PPI network and cytoHubba hub-gene files |
| **Enrichment** | `GET` | `/api/go`, `/api/kegg` | Retrieve GO (`BP`/`MF`/`CC`) and KEGG pathway enrichment records |
| **Enrichment** | `POST` | `/api/go/upload`, `/api/kegg/upload` | Import GO and KEGG enrichment CSV/TSV datasets |
| **Data Mgmt** | `GET` | `/api/datasets/uploads` | Audit log of imported dataset files |
| **Data Mgmt** | `POST` | `/api/datasets/upload/{dataset_type}` | Unified validated importer (`docking`, `ppi`, `hub_genes`, `go`, `kegg`, `compound_targets`, `gene_disease`) supporting `replace`, `replace_uploaded`, or `append` |
| **Data Mgmt** | `DELETE` | `/api/datasets/{dataset_type}` | Clear imported rows for a specific dataset type back to pending state |
| **Reports** | `GET` | `/api/reports/csv/{section}`, `/api/reports/pdf` | Export module CSVs (`compounds`, `proteins`, `docking`, `ppi`, `hub_genes`, `go`, `kegg`, `compound_targets`) or compiled PDF research summary |
| **Assistant** | `GET` | `/api/assistant/status` | Non-sensitive LLM configuration status, suggested prompts & live database counts |
| **Assistant** | `POST` | `/api/assistant/chat` | Project-aware scientific tutor Q&A & Python-verified formula calculation endpoint |

---

## 11. Scientific Limitations

- **No Dynamic Web Docking:** DiscDockNet displays and audits previously executed AutoDock 4.2.6 results; it does not run live conformational docking on user requests.
- **Predictions vs. Experimental Affinity:** Docking scores ($\Delta G$ in kcal/mol) and docking-derived $K_i$ estimates ($\exp(\Delta G / RT)$) rely on simplified scoring functions, rigid/semi-flexible target assumptions, and ~2–3 kcal/mol approximation error—they are **never** equivalent to experimentally measured $K_i$, $K_d$, or $\text{IC}_{50}$ values.
- **Incomplete Target Docking Coverage:** Imported docking currently covers `5` of the `14` cataloged proteins (`25` pairs); the remaining `9` targets lack imported docking runs.
- **Non-Exhaustive Experimental Curation:** The `4` curated compound–target records represent verified primary/ChEMBL findings imported in Stage 3; unimported pairs are unverified rather than proven negative interactions.
- **Enrichment & Network Caveats:** Over-representation (hypergeometric / ORA) and STRING PPI centrality indicate statistical and topological associations—not proof of pathway activation, biological causality, or druggability.
- **No Clinical Efficacy Claims:** DiscDockNet provides hypothesis-generating bioinformatics analysis only and does not evaluate pharmacokinetics, avascular disc bioavailability, toxicity, or therapeutic clinical efficacy against IVDD.
- **Local Development Access Controls:** As currently configured in source, upload/delete endpoints have no authentication guard and CORS origins are restricted to localhost development ports (`localhost:5173`, `127.0.0.1:5173`, `localhost:3000`, `127.0.0.1:3000`).

---

## 12. Future Scope

- **Public Deployment Hardening (Planned):** Environment-configurable CORS origins (`CORS_ORIGINS`), read-only public evaluator mode (`PUBLIC_READ_ONLY`) to protect `/upload` and `DELETE` endpoints, configurable `DISCDOCKNET_DB_PATH` with automated dataset bootstrapping, and Render Blueprint deployment files.
- **Expanded Docking Coverage:** Completing and importing validated AutoDock runs for the remaining 9 IVDD targets (`ADAMTS5`, `MMP7`, `TNF`, `IL6`, `HIF1A`, `SOX9`, `STAT3`, `COL2A1`, `ACAN`).
- **Additional Experimental Evidence Curation:** Continued Stage 3 literature and BioAssay verification across remaining compound–target pairs while preserving experimental endpoint distinctions.
- **Experimental Wet-Lab Validation:** Prioritizing top computational/network hypotheses (e.g., MMP13, SIRT1, IKBKB, NLRP3, STAT3) for biochemical and disc-cell validation outside the platform.

---

## 13. References & Acknowledgements

- **Molecular Docking:** AutoDock 4.2.6 (Morris et al., *Journal of Computational Chemistry*, 2009)
- **Protein–Protein Interactions:** STRING v12 Database ([string-db.org](https://string-db.org/))
- **Network Visualization & Hub Analysis:** Cytoscape & cytoHubba ([cytoscape.org](https://cytoscape.org/)), Cytoscape.js
- **Functional Enrichment:** g:Profiler (`GOSt`) ([biit.cs.ut.ee/gprofiler](https://biit.cs.ut.ee/gprofiler)), Gene Ontology Consortium, KEGG Pathway Database
- **Compound, Target & Bioactivity Databases:** PubChem ([pubchem.ncbi.nlm.nih.gov](https://pubchem.ncbi.nlm.nih.gov/)), ChEMBL ([ebi.ac.uk/chembl](https://www.ebi.ac.uk/chembl/)), UniProt ([uniprot.org](https://www.uniprot.org/)), RCSB PDB ([rcsb.org](https://www.rcsb.org/)), PubMed / PubMed Central, Open Targets, DisGeNET
- **LLM Integration:** Google Gemini API (`generateContent`)
