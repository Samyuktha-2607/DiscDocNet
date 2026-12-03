# DiscDockNet

**DiscDockNet: Integrated Molecular Docking and Network-Based Analysis Reveals Multitarget Interaction Patterns of Nutraceutical Compounds in Intervertebral Disc Degeneration**

DiscDockNet is an integrated full-stack bioinformatics research application for organizing, validating, analyzing, and visualizing molecular docking results, protein–protein interaction (PPI) networks, hub genes, Gene Ontology (GO) enrichment, and KEGG pathway enrichment across five nutraceutical compounds (**Curcumin**, **Quercetin**, **Resveratrol**, **Melatonin**, and **Baicalein**) and key Intervertebral Disc Degeneration (IVDD)–associated proteins.

---

## Key Features & Modules

1. **Dashboard**: Project overview, summary statistics cards, physicochemical charts (Recharts), workflow readiness tracking, and dataset upload audit log.
2. **Compound Explorer**: Five reference nutraceutical compounds with PubChem CID, formula, molecular weight, canonical SMILES, Lipinski/ADME properties, 2D chemical structures rendered directly from `datasets/raw/compounds/*.sdf` (via RDKit if installed, or built-in V2000 SVG projection), and imported compound–target associations.
3. **Protein Explorer**: Catalog of 14 IVDD-associated proteins (`ADAMTS5`, `MMP7`, `MMP13`, `TNF`, `IL6`, `IL1B`, `IKBKB`/`IKKβ`, `NLRP3`, `HIF1A`, `SIRT1`, `SOX9`, `STAT3`, `COL2A1`, `ACAN`) with UniProt/PDB IDs and support for Open Targets / DisGeNET CSV/TSV imports.
4. **Molecular Docking (AutoDock 4.2.6)**: Displays `"Docking analysis pending"` until authentic docking CSV/TSV results are imported. Stores binding energy, RMSD, Ki, hydrogen bonds, and interacting residues with filtering by compound and target protein.
5. **PPI Network Analysis (Cytoscape.js)**: Interactive interactome graph supporting zoom, pan, node selection, neighbor exploration, confidence filtering, and STRING CSV/TSV or JSON imports.
6. **Hub Gene Analysis**: Displays Cytoscape / cytoHubba rankings, centrality scores, algorithms (MCC, Degree, Betweenness, Closeness), and charts from imported files.
7. **Gene Ontology (GO) Analysis**: Biological Process (BP), Molecular Function (MF), and Cellular Component (CC) enrichment tables and `-log10(P-Value)` charts from imported CSV/TSV datasets.
8. **KEGG Pathway Analysis**: Lists reference IVDD pathway categories without claiming statistical significance until real KEGG enrichment statistics are uploaded.
9. **Global Search**: Unified search across compounds, proteins, gene symbols, PDB IDs, docking records, hub genes, GO terms, and KEGG pathways.
10. **Report Generation & Provenance**: Export any module as CSV or download a compiled PDF research summary (`ReportLab`). All uploaded CSV/TSV/JSON files are preserved in `datasets/uploads/` and logged in SQLite.

---

## Scientific Data Integrity Policy

- No binding energies, PPI interactions, hub gene rankings, GO terms, or KEGG p-values are fabricated.
- Modules without imported computational/experimental datasets remain empty and explicitly show pending states.
- Association with IVDD or favorable docking scores alone are never represented as validated therapeutic inhibition.

---

## Project Structure

```text
DiscDockNet/
├── backend/
│   ├── main.py                # FastAPI app + Swagger (/docs)
│   ├── database.py            # SQLite SQLAlchemy setup
│   ├── models.py              # ORM tables
│   ├── schemas.py             # Pydantic schemas
│   ├── init_db.py             # DB initialization & reference seeding
│   ├── requirements.txt
│   ├── routes/                # Modular REST API routers
│   ├── services/              # SDF parser, CSV/TSV/JSON importer, PDF/CSV reports
│   └── tests/                 # Pytest API & upload validation suite
├── frontend/
│   ├── package.json
│   ├── vite.config.js         # Proxies /api -> http://127.0.0.1:8000
│   └── src/
│       ├── components/        # Cytoscape graph, upload panel, notices
│       ├── pages/             # All 10 research modules
│       ├── services/api.js    # REST client
│       └── styles/app.css     # Navy/teal scientific UI theme
├── datasets/
│   ├── raw/compounds/         # Reference .sdf files
│   ├── processed/             # Reference compounds.csv & proteins.csv
│   ├── results/               # Target directory for analysis CSVs
│   └── uploads/               # Preserved timestamped user uploads
└── README.md
```

---

## Setup & Running Locally

### 1. Backend (FastAPI + SQLite)

```powershell
cd d:\DiscDockNet\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python init_db.py
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

- FastAPI Swagger documentation: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/api/health`

### 2. Frontend (React + Vite)

Open a second terminal:

```powershell
cd d:\DiscDockNet\frontend
npm install
npm run dev
```

- Application URL: `http://localhost:5173`

### 3. Running Backend Tests

```powershell
cd d:\DiscDockNet\backend
.\.venv\Scripts\pytest.exe -v tests/test_api.py
```

---

## Supported Dataset Upload Formats

| Dataset Type | Accepted Formats | Required Columns (Aliases Supported) |
|---|---|---|
| **Docking** | `.csv`, `.tsv` | `compound_name`, `target_gene`, `binding_energy` |
| **PPI Network** | `.csv`, `.tsv`, `.json` | `protein_a` (`#node1`), `protein_b` (`node2`) |
| **Hub Genes** | `.csv`, `.tsv` | `gene_symbol` (`name`), `ranking` (`rank`), `centrality_score` (`score`) |
| **Gene Ontology** | `.csv`, `.tsv` | `category` (`BP`/`MF`/`CC`), `term_id`, `term_name`, `gene_count`, `p_value` |
| **KEGG Pathways** | `.csv`, `.tsv` | `pathway_id`, `pathway_name`, `gene_count`, `p_value` |
| **Compound–Target** | `.csv`, `.tsv` | `compound_name`, `gene_symbol` |
| **Open Targets / DisGeNET** | `.csv`, `.tsv` | `gene_symbol` (`target.approvedSymbol` / `geneSymbol`) |
