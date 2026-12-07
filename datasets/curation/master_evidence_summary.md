# DiscDockNet Stage 3 Consolidated Master Compound–Target Evidence Summary

## Consolidated Scope & Provenance Integrity

- **Master Dataset File:** `datasets/curation/master_compound_target_evidence.csv`
- **Input Sources Consolidated:**
  1. `curcumin_target_literature_review.csv` (`14` source records across 12 Curcumin targets)
  2. `compound_target_curation_worksheet.csv` (`2` BindingDB candidate records: `Curcumin–MMP13` and `Curcumin–NLRP3` preserved separately)
  3. `remaining_compounds_literature_review.csv` (`58` source records across Quercetin, Resveratrol, Melatonin, and Baicalein × 14 targets)
- **Exact Duplicates Removed (Without Merging Distinct Assays/Endpoints):** `0`
- **Safety Guardrails:** `compound_target_import_template.csv` (`0` data rows), `compound_target_curation_worksheet.csv` (`2` rows), and `backend/discdocknet.db` (`0` `compound_targets` rows) remain completely unmodified.

## Executive Metrics (Required Counts)

| Metric | Count |
| :--- | :---: |
| **Total unique compound-target pairs** | **70** (`5 compounds × 14 targets`) |
| **Total source records** | **74** |
| **Direct biochemical activity records** | **4** (`3` unique pairs) |
| **Qualitative binding records** | **1** (`1` unique pair) |
| **Functional evidence records** | **30** (`29` unique pairs at highest pair tier) |
| **Expression evidence records** | **35** (`33` unique pairs at highest pair tier) |
| **Unresolved records** | **3** (`3` unique pairs) |
| **Missing evidence records** | **1** (`1` unique pair) |

## Record-Level Breakdown by Compound (`74` Total Source Records)

| Compound | Direct Biochem. | Qual. Binding | Cell Functional | Gene Expression | Unresolved | No Evidence | Total Records |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Curcumin** | 1 | 1 | 6 | 7 | 1 | 0 | 16 |
| **Quercetin** | 1 | 0 | 7 | 6 | 1 | 0 | 15 |
| **Resveratrol** | 2 | 0 | 7 | 6 | 0 | 0 | 15 |
| **Melatonin** | 0 | 0 | 5 | 9 | 0 | 0 | 14 |
| **Baicalein** | 0 | 0 | 5 | 7 | 1 | 1 | 14 |

## Unique Pair-Level Classification Breakdown (`70` Pairs, Highest Evidence Tier per Pair)

| Compound | Direct Biochem. | Qual. Binding | Cell Functional | Gene Expression | Unresolved | No Evidence | Total Pairs |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Curcumin** | 1 | 1 | 5 | 6 | 1 | 0 | 14 |
| **Quercetin** | 1 | 0 | 7 | 5 | 1 | 0 | 14 |
| **Resveratrol** | 1 | 0 | 7 | 6 | 0 | 0 | 14 |
| **Melatonin** | 0 | 0 | 5 | 9 | 0 | 0 | 14 |
| **Baicalein** | 0 | 0 | 5 | 7 | 1 | 1 | 14 |

## Detailed Direct, Qualitative Binding, Unresolved, and Missing Records

### 1. Direct Biochemical Activity (`4` Records Across `3` Pairs)
- **Curcumin – MMP13 (`P45452`) [`REC-004`]:** BindingDB (`entryid=3954; ki_result_id=75939; ligand=BDBM29532`), **`IC50 = 10350 nM`** (`Enzyme inhibition`). Candidate preserved separately from `compound_target_curation_worksheet.csv`; assay ID and primary PMID still need checking.
- **Quercetin – MMP13 (`P45452`) [`REC-019`]:** ChEMBL (`CHEMBL2051217`, `activity_id=10950095`, PubChem `AID 670315`), human recombinant MMP13 catalytic domain fluorimetric assay, **`IC50 = 8460.0 nM`** (`PMID 22658537`, `DOI: 10.1016/j.bmc.2012.04.063`). *(Kept separate from rat/mouse chondrocyte MMP-13 expression record `REC-020`.)*
- **Resveratrol – SIRT1 (`Q96EB6`) [`REC-041`, `REC-042`]:** Direct allosteric activation of recombinant human SIRT1 (`CHEMBL933817`, `PMID 18046409`, label-free MS **`EC50 = 46200.0 nM`**, `201%` activity; `CHEMBL2343194` `EC50 = 23600.0 nM` WT vs `87200.0 nM` R446A mutant) preserved separately from the conflicting substrate-dependence record (`CHEMBL3859515` `RHKK(Ac)W-NH2` inhibition at `100 uM`, `PMID 27669815`; `PMID 23663735`).

### 2. Direct Qualitative Binding (`1` Record, `1` Pair)
- **Curcumin – STAT3 (`P40763`) [`REC-013`]:** Open-access full text (`PMC5913338`, `PMID 29686295`) demonstrates covalent binding to recombinant human STAT3 at Cys251/Cys259 (LC-MS/MS, pull-down, C259S mutagenesis) without a quantitative `Kd`/`Ki`/`IC50`. *(Kept separate from ChEMBL cell-based STAT3 luciferase reporter `IC50`s in `REC-014`.)*

### 3. Unresolved Evidence (`3` Records Across `3` Pairs)
- **Curcumin – NLRP3 (`Q96P20`) [`REC-009`]:** BindingDB (`entryid=50012079; ki_result_id=51370052; ligand=BDBM50140172; assay=CHEMBL_2048179 (CHEMBL4702878)`), cell-based THP-1 **`IC50 = 24200 nM`**, `PMID 32989985`; preserved separately from `compound_target_curation_worksheet.csv` with compound-specific primary publication attribution marked unresolved.
- **Quercetin – SIRT1 (`Q96EB6`) [`REC-027`]:** ChEMBL `CHEMBL5227979` (`Activity = 60.0 %` at `312.5 uM`, `SIRT1 (unknown origin)`) cites SIRT6 perspective `PMID 34213345`; cellular NP-cell protection (`PMID 33363176`) shows EX-527 sensitivity confounded by AMPK/mitophagy.
- **Baicalein – STAT3 (`P40763`) [`REC-072`]:** Chinese-language `PMID 38812197` reports SPR pull-down **`KD = 19.7 uM`** on an unspecified STAT3 chip and `PMID 41344519` reports CETSA engagement, whereas `PMID 38684798` identifies upstream **JAK2** direct binding.

### 4. Missing Evidence (`1` Record, `1` Pair)
- **Baicalein – MMP7 (`P09237`) [`REC-062`]:** `0` hits found across ChEMBL (`CHEMBL8260`), BindingDB, PubChem BioAssay, and PubMed.

## Complete 5 × 14 Master Matrix (Highest Evidence Tier per Pair)

| Gene | UniProt | Curcumin | Quercetin | Resveratrol | Melatonin | Baicalein |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **ADAMTS5** | `Q9UNA0` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` |
| **MMP7** | `P09237` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `No evidence found` |
| **MMP13** | `P45452` | `Direct biochemical activity` | `Direct biochemical activity` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` |
| **TNF** | `P01375` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` |
| **IL6** | `P05231` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` |
| **IL1B** | `P01584` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` |
| **IKBKB** | `O14920` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Gene-expression evidence` | `Cell-based functional evidence` |
| **NLRP3** | `Q96P20` | `Unresolved evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` |
| **HIF1A** | `Q16665` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Gene-expression evidence` | `Gene-expression evidence` |
| **SIRT1** | `Q96EB6` | `Gene-expression evidence` | `Unresolved evidence` | `Direct biochemical activity` | `Cell-based functional evidence` | `Gene-expression evidence` |
| **SOX9** | `P48436` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` |
| **STAT3** | `P40763` | `Direct qualitative binding` | `Cell-based functional evidence` | `Cell-based functional evidence` | `Gene-expression evidence` | `Unresolved evidence` |
| **COL2A1** | `P02458` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` |
| **ACAN** | `P16112` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` | `Gene-expression evidence` |
