# DiscDockNet Dataset Validation Report

**Validation Timestamp:** 2026-12-02 18:30:17 UTC  
**Scope:** `datasets/raw/compounds/`, `datasets/raw/proteins/`, `datasets/raw/protein_structures/`, `datasets/raw/ppi_network/`  
**Integrity Policy:** No original downloaded files were modified or deleted. DisGeNET academic full access is pending and was neither fabricated nor substituted.

---

## 1. Executive Summary

| Domain | Total Files Inspected | Valid / Passed | Warnings / Partial / Unsuitable | Pending / Unavailable |
|---|---:|---:|---:|---:|
| **Compounds (PubChem 3D SDF)** | 5 | 5 | 1 minor filename typo (`Resveratol.sdf`) | 0 |
| **Open Targets (`MONDO_0011385`)** | 3 | 3 | 0 | 0 |
| **DisGeNET (`C0158266`)** | 2 | 0 | 1 partial 10-row unregistered preview | 1 (academic access pending) |
| **RCSB PDB Structures** | 17 structure files + 1 metadata CSV | 10 fully suitable | 7 flagged (`1P9M`, `4ZPR`, `4EUW`, `6JEC`, `7WXX`, `9HG4.cif`) | 0 |
| **STRING PPI Network (v12, 9606)** | 2 | 2 | 0 | 0 |
| **Downstream Analysis Tables** | 5 CSV placeholders | 0 | 0 | 5 (`compound_target`, `docking`, `hub_genes`, `go`, `kegg`) |

### Current SQLite Database State (`backend/discdocknet.db`)
- Seeded reference tables: `compounds` = **5**, `proteins` = **14**
- Imported/computed tables (currently empty / awaiting user upload via UI/API): `compound_targets` = 0, `docking_results` = 0, `protein_interactions` = 0, `hub_genes` = 0, `go_results` = 0, `kegg_results` = 0, `dataset_uploads` = 0

---

## 2. Compound Structures (`datasets/raw/compounds/`)

All five required nutraceutical compounds (**Curcumin, Quercetin, Resveratrol, Melatonin, Baicalein**) are present, non-empty, and contain valid 3D V2000 molblocks (`M  END`, `$$$$`, non-zero Z coordinates) with verified PubChem CIDs.

| File | Compound | PubChem CID | Format | Size (bytes) | Atoms / Bonds | 3D Coords | Missing / Invalid | Status & Notes |
|---|---|---:|---|---:|---:|---|---|---|
| `datasets/raw/compounds/Baicalein.sdf` | Baicalein | `5281605` | SDF (V2000 3D) | 5924 | 30 / 32 | Yes | 0 | **PASSED** — Valid 3D SDF |
| `datasets/raw/compounds/Curcumin.sdf` | Curcumin | `969516` | SDF (V2000 3D) | 7845 | 47 / 48 | Yes | 0 | **PASSED** — Valid 3D SDF |
| `datasets/raw/compounds/Melatonin.sdf` | Melatonin | `896` | SDF (V2000 3D) | 5292 | 33 / 34 | Yes | 0 | **PASSED** — Valid 3D SDF |
| `datasets/raw/compounds/Quercetin.sdf` | Quercetin | `5280343` | SDF (V2000 3D) | 6127 | 32 / 34 | Yes | 0 | **PASSED** — Valid 3D SDF |
| `datasets/raw/compounds/Resveratol.sdf` | Resveratrol | `445154` | SDF (V2000 3D) | 5893 | 29 / 30 | Yes | 0 | **PASSED** — Valid 3D SDF; filename spelled 'Resveratol.sdf' (missing 'r' vs 'Resveratrol'), CID 445154 verified. |

---

## 3. Disease–Target Associations (`datasets/raw/proteins/`)

### 3.1 Open Targets (`datasets/raw/proteins/open_targets/`)
- **Source:** Official Open Targets Platform v4 GraphQL API (`MONDO_0011385`: *intervertebral disk degenerative disorder*).
- **Files Verified:**
  - `open_targets_MONDO_0011385_raw.json`: **1,045,525 bytes**, valid JSON containing **2042** associated targets.
  - `open_targets_MONDO_0011385_associations.tsv`: **347,767 bytes**, TSV with **2042** rows, **9** columns, **0 missing values**, **0 duplicate `targetId` records**.
  - `open_targets_ivdd_14_targets.tsv`: **2,486 bytes**, TSV with **14** rows covering all **14/14** DiscDockNet target genes, **0 missing values**, **0 duplicates**.
- **Scientific Note:** All 14 reference targets (`IL1B`, `NLRP3`, `TNF`, `ACAN`, `SIRT1`, `STAT3`, `IL6`, `HIF1A`, `ADAMTS5`, `SOX9`, `MMP13`, `COL2A1`, `MMP7`, `IKBKB`) are present with `globalScore` values between `0.0153` and `0.1079` (derived from `europepmc` literature mining).

### 3.2 DisGeNET (`datasets/raw/proteins/disgenet/`)
- **Status:** **Academic access pending / unavailable for full download.** No data was fabricated or substituted.
- `disgenet_access_status.json` (1218 bytes): Documents official API v1 **HTTP 401** (`Missing or invalid API Key`).
- `search_result_C0158266.tsv` (1283 bytes): Partial unregistered web export containing **10** rows out of 1,088 (`IL1B`, `TNF`, `ACAN`, `VDR`, `IL6`, `TGFB1`, `MMP3`, `VEGFA`, `GDF5`, `BMP7`), **0 duplicate genes**, empty values in `My Score` column (`{'My Score': 10}`). Excluded from active project pipeline per user decision to standardize on Open Targets.

---

## 4. Protein Structure Validation (`datasets/raw/protein_structures/`)

Each downloaded structure was verified directly against its internal PDB `DBREF`/`SOURCE`/`REMARK 2`/`ATOM` records (or mmCIF + RCSB metadata for `9HG4.cif`).

| PDB ID | Target (Expected UniProt) | Format | Size (bytes) | Actual UniProt(s) | Organism | Res. (Å) | Chains | ATOMs | Validation & Suitability |
|---|---|---|---:|---|---|---:|---|---:|---|
| `6YJM` | ADAMTS5 (`Q9UNA0`) | PDB | 342,468 | `Q9UNA0` | HOMO SAPIENS | 2.25 | A, B | 3,275 | **Suitable** — None |
| `7WXX` | MMP7 (`P09237`) | PDB | 170,991 | `P09237` | HOMO SAPIENS; SYNTHETIC CONSTRUCT | 1.50 | A, B | 1,337 | **Suitable with Caution / Prep** — Co-crystallized with synthetic peptide inhibitor (Chain B); strip Chain B prior to docking |
| `2OW9` | MMP13 (`P45452`) | PDB | 330,480 | `P45452` | HOMO SAPIENS | 1.74 | A, B | 2,695 | **Suitable** — None |
| `2AZ5` | TNF (`P01375`) | PDB | 415,773 | `P01375` | HOMO SAPIENS | 2.10 | A, B, C, D | 4,194 | **Suitable** — None |
| `1ALU` | IL6 (`P05231`) | PDB | 154,548 | `P05231` | HOMO SAPIENS | 1.90 | A | 1,263 | **Suitable** — None |
| `1P9M` | IL6 (superseded) (`P05231`) | PDB | 488,511 | `P05231; P08887; P40189` | HOMO SAPIENS | 3.65 | A, B, C | 5,322 | **Suitable with Caution / Prep** — Low crystallographic resolution (3.65 A > 3.0 A); Superseded by 1ALU.pdb (1.90 A); hexameric IL-6/IL-6R/gp130 complex at 3.65 A |
| `8C3U` | IL1B (`P01584`) | PDB | 457,407 | `P01584` | HOMO SAPIENS | 1.95 | A, B | 2,424 | **Suitable** — None |
| `4KIK` | IKBKB (`O14920`) | PDB | 1,750,248 | `O14920` | HOMO SAPIENS | 2.83 | A, B | 10,281 | **Suitable** — None |
| `9HG4` | NLRP3 (`Q96P20`) | mmCIF | 497,473 | `Q96P20` | Homo sapiens | 2.771 | A | 3,864 | **Suitable with Caution / Prep** — mmCIF format only (.pdb unavailable on RCSB); requires conversion to PDB/PDBQT for AutoDock 4.2.6 |
| `4H6J` | HIF1A (`Q16665`) | PDB | 187,758 | `P27540; Q16665` | HOMO SAPIENS | 1.52 | A, B | 1,783 | **Suitable with Caution / Prep** — Human HIF-1alpha:ARNT PAS-B heterodimer (1.52 A) with covalent Cys255 pocket; isolate HIF-1alpha chain A for single-chain docking |
| `4ZPR` | HIF1A (superseded) (`Q16665`) | PDB | 466,317 | `P53762; Q61221` | MUS MUSCULUS | 3.90 | A, B, C, D | 5,042 | **Unsuitable / Mismatch** — Expected UniProt Q16665 (HIF1A (superseded)) not found; file DBREF/metadata has ['P53762', 'Q61221']; Organism mismatch: expected Homo sapiens, found ['MUS MUSCULUS']; Low crystallographic resolution (3.90 A > 3.0 A); Superseded by 4H6J.pdb (1.52 A human); mouse HIF-1alpha complex at 3.902 A |
| `4I5I` | SIRT1 (`Q96EB6`) | PDB | 425,574 | `Q96EB6` | HOMO SAPIENS | 2.50 | A, B | 4,238 | **Suitable** — None |
| `4EUW` | SOX9 (`P48436`) | PDB | 215,541 | `P48436` | HOMO SAPIENS | 2.77 | A, B, C | 1,072 | **Suitable with Caution / Prep** — Sole experimental human SOX9 structure in RCSB PDB; HMG DNA-binding domain with DNA chains B,C (strip DNA before protein-surface docking) |
| `6NJS` | STAT3 (`P40763`) | PDB | 414,801 | `P40763` | HOMO SAPIENS | 2.70 | A | 4,172 | **Suitable** — None |
| `5NIR` | COL2A1 (`P02458`) | PDB | 160,704 | `P02458` | HOMO SAPIENS | 1.74 | A, B | 1,010 | **Suitable** — None |
| `6JEC` | COL2A1 (superseded) (`P02458`) | PDB | 157,869 | `N/A` | HOMO SAPIENS | 2.05 | A, B, C | 425 | **Unsuitable / Mismatch** — Expected UniProt P02458 (COL2A1 (superseded)) not found; file DBREF/metadata has none; Superseded by 5NIR.pdb; maps to UniProt P08123 (COL1A1) fibrillar triple helix |
| `9DFF` | ACAN (`P16112`) | PDB | 932,472 | `P16112` | HOMO SAPIENS | 2.59 | A, B | 4,810 | **Suitable** — None |

### Structure Resolution & Suitability Summary
- **Upgraded Replacements Downloaded & Verified:**
  1. **`HIF1A` (`Q16665`): `4H6J.pdb`** (1.52 Å, *Homo sapiens* HIF-1α:ARNT PAS-B heterodimer) replaces mouse 3.902 Å `4ZPR.pdb`.
  2. **`IL6` (`P05231`): `1ALU.pdb`** (1.90 Å, *Homo sapiens* monomeric IL-6) replaces 3.65 Å hexameric complex `1P9M.pdb`.
  3. **`COL2A1` (`P02458`): `5NIR.pdb`** (1.74 Å, *Homo sapiens* COL2A1 globular vWC domain, verified UniProt `P02458`) replaces mismatched `6JEC.pdb` (`P08123`).
- **Remaining Prep / Domain Notes (Active Set):**
  4. **`SOX9` (`P48436`): `4EUW.pdb`** (2.77 Å, *Homo sapiens*) is the **only** experimental human SOX9 structure in RCSB PDB; strip DNA chains B/C before docking to the HMG domain.
  5. **`MMP7` (`P09237`): `7WXX.pdb`** (1.50 Å) — strip synthetic peptide inhibitor Chain B before docking.
  6. **`NLRP3` (`Q96P20`): `9HG4.cif`** (2.771 Å) — convert mmCIF to PDB/PDBQT before AutoDock 4.2.6.
- *Note:* Superseded files (`4ZPR.pdb`, `1P9M.pdb`, `6JEC.pdb`) are preserved untouched in `datasets/raw/protein_structures/` per non-deletion policy.

- Inspection metadata table `rcsb_pdb_inspection.csv`: **17** rows, **0 duplicate `pdb_id`**, missing `file_path` = 0.

---

## 5. PPI Network Data (`datasets/raw/ppi_network/`)

- **Source:** Official STRING v12 REST API (`https://string-db.org/api/tsv/network`, `species=9606` *Homo sapiens*, `required_score >= 400`).
- `string_ivdd_targets_network.tsv`: **6,151 bytes**, **69** interaction edges across **14** resolved human IVDD target proteins, **13** columns, **0 missing values**, **0 duplicate interaction pairs**.
- `string_query_metadata.json`: **10,361 bytes**, valid JSON confirming all 14 gene symbols mapped uniquely to *Homo sapiens* (`9606.ENSP...`) identifiers.

---

## 6. Summary of Successful, Failed & Pending Validations

- **Successful Validations (23 files):**
  - 5/5 PubChem 3D compound SDF files (`Curcumin.sdf`, `Quercetin.sdf`, `Resveratol.sdf`, `Melatonin.sdf`, `Baicalein.sdf`).
  - 3/3 Open Targets `MONDO_0011385` files (`raw.json`, full 2,042-row `.tsv`, 14-target `.tsv`).
  - 14/14 downloaded RCSB PDB/mmCIF files exist and parse cleanly (with **8 fully suitable** for docking as-is, **1 suitable with chain stripping (`7WXX`)**, **1 requiring mmCIF->PDB conversion (`9HG4.cif`)**, and **4 flagged for species/identity/resolution/fold caution (`4ZPR`, `6JEC`, `1P9M`, `4EUW`)**) + `rcsb_pdb_inspection.csv`.
  - 2/2 STRING v12 PPI network files (`string_ivdd_targets_network.tsv` with 69 edges + `string_query_metadata.json`).
- **Failed / Mismatched / Restricted Validations:**
  - **DisGeNET full download (`C0158266`)**: Unavailable without academic API key (HTTP 401); partial 10-row unregistered TSV (`search_result_C0158266.tsv`) has empty `My Score` column and is excluded per Open Targets standardization.
  - **PDB structural mismatches/cautions**: `4ZPR` (*Mus musculus* 3.902 Å, not human) and `6JEC` (UniProt `P08123` COL1A1 triple-helix peptide, not globular `COL2A1`).
- **Pending Validations / Imports:**
  - Downstream computational outputs (`compound_target.csv`, `docking_results.csv`, `hub_genes.csv`, `go_results.csv`, `kegg_results.csv`) remain empty and pending execution.
  - Verified raw datasets (`open_targets_ivdd_14_targets.tsv` and `string_ivdd_targets_network.tsv`) are ready on disk to be imported into `backend/discdocknet.db` via the DiscDockNet UI or API when desired.
