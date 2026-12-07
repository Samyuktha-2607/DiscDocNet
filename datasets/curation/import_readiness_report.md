# DiscDockNet Stage 3 Compound–Target Import Readiness Report

## Executive Summary

- **Import-Ready File:** `datasets/curation/compound_target_import_ready.csv`
- **Source Master Worksheet:** `datasets/curation/master_compound_target_evidence.csv` (`74` total source records across `70` compound–target pairs)
- **Schema Verified:** Exact `11`-column layout matching `compound_target_import_template.csv` and `backend/services/import_service.py` (`import_compound_target_dataset`).
- **Master Source Records Included:** **3** (`REC-019`, `REC-041` [split into 2 distinct wild-type `EC50` assays], and `REC-013`) -> **`4` import-ready rows** covering **`3` verified direct compound–target pairs**.
- **Master Source Records Excluded:** **71** (`1` unverified BindingDB candidate `REC-004`, `1` unquantified SIRT1 inhibition caveat `REC-042`, `3` unresolved records, `30` cell-based functional records, `35` gene-expression records, `1` missing-evidence record).
- **Production Database & Template Guardrails:** `discdocknet.db` (`0` `compound_targets` rows), `master_compound_target_evidence.csv` (`74` rows), `compound_target_curation_worksheet.csv` (`2` rows), and `compound_target_import_template.csv` (`0` data rows) remain untouched.

## Included Import-Ready Records (`4` Rows from `3` Master Records)

| Import Row | Master Record ID | Compound | Gene | Interaction Type | Activity Endpoint & Value | Assay ID | PMID | Source Record ID | Evidence Source | Verification Rationale |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `REC-019` | `Quercetin` | `MMP13` | `Enzyme inhibition (human recombinant catalytic domain)` | `IC50 = 8460.0 nM` | `CHEMBL2051217` | `22658537` | `ChEMBL activity_id=10950095; molecule=CHEMBL50; PubChem AID=670315` | `ChEMBL` | Verified cell-free inhibition of recombinant human MMP13 catalytic domain (`CHEMBL50` parent aglycone, `P45452`). |
| 2 | `REC-041` | `Resveratrol` | `SIRT1` | `Allosteric activation (label-free mass spectrometry)` | `EC50 = 46200.0 nM` | `CHEMBL933817` | `18046409` | `ChEMBL activity_id=2150772; molecule=CHEMBL165; PubChem AID=331040` | `ChEMBL` | Verified label-free MS positive allosteric activation of recombinant *trans*-resveratrol (`CHEMBL165`) on human SIRT1 (`Q96EB6`). Preserved as activation, not inhibition. |
| 3 | `REC-041` | `Resveratrol` | `SIRT1` | `Allosteric activation (fluorometric ac-RHKKac-AMC assay)` | `EC50 = 23600.0 nM` | `CHEMBL2343194` | `23316803` | `ChEMBL activity_id=12683403; molecule=CHEMBL165; PubChem AID=735925` | `ChEMBL` | Distinct fluorometric `ac-RHKKac-AMC` assay using SIRT1 (156–664) from `REC-041`; preserved separately as allosteric activation (`EC50`) with fluorophore-dependent substrate mechanism noted in `PMID 23316803`. |
| 4 | `REC-013` | `Curcumin` | `STAT3` | `Direct covalent binding (Cys251/Cys259, LC-MS/MS and pull-down)` | *(Empty — qualitative binding)* | *(Empty)* | `29686295` | `PMC5913338; PMID=29686295` | `PubMed Central (PMC5913338)` | Verified open-access full text showing covalent adduction to recombinant human STAT3 at Cys251/Cys259 and C259S loss of binding; numerical activity fields and `confidence_score` kept blank. |

### Handling of Sub-Measurements Within `REC-041` & `REC-042` (`Resveratrol–SIRT1`)
- **`REC-041` Included Measurements:** The two distinct wild-type recombinant SIRT1 `EC50` assays (`CHEMBL933817` label-free MS `EC50 = 46200.0 nM` and `CHEMBL2343194` fluorometric `EC50 = 23600.0 nM`) are imported as separate rows with `interaction_type` explicitly set to **Allosteric activation**.
- **Omitted Mutant / Duplicate-Reference Readouts:** `CHEMBL2343191` (`EC50 = 87200.0 nM`) tested an engineered `R446A` point mutant rather than wild-type human SIRT1, and `CHEMBL999423` / `CHEMBL4007782` / `CHEMBL5152591` (`EC1.5 = 46.0–46.2 uM`) cite/restate the `46.2 uM` reference value rather than distinct `EC50` measurements.
- **`REC-042` Excluded:** Documents substrate-dependent inhibition at `100 uM` with `RHKK(Ac)W-NH2` (`CHEMBL3859515`, `PMID 27669815`) and `10–20 uM` FDL (`CHEMBL4185127`, `PMID 29317167`) without any quantitative `IC50`/`EC50`. Excluded so Resveratrol–SIRT1 is not mislabeled as inhibition.

## Excluded Master Records (`71` Source Records Excluded)

### A. Specifically Evaluated Direct / Candidate / Unresolved Exclusions (`6` Records)

| Master Record ID | Pair | Master Classification | Reported Summary | Exclusion Reason |
| :---: | :--- | :--- | :--- | :--- |
| `REC-004` | `Curcumin–MMP13` | `Direct biochemical activity` | `IC50 = 10350 nM` (`BindingDB entryid=3954; ki_result_id=75939`) | Primary `assay_id` and primary publication `pmid` remain unverified in BindingDB metadata; excluded per Requirement 4 until checked against primary PubChem BioAssay / paper. |
| `REC-042` | `Resveratrol–SIRT1` | `Direct biochemical activity` (caveat) | `Inhibition at 100 uM with RHKK(Ac)W-NH2 (CHEMBL3859515)` | Qualitative/single-concentration substrate-dependence caveat lacking quantitative `IC50`/`EC50`; excluded so Resveratrol–SIRT1 is not labeled as inhibition. |
| `REC-009` | `Curcumin–NLRP3` | `Unresolved evidence` | `IC50 = 24200 nM` (`PMID 32989985`) | Cell-based THP-1 inflammasome readout with unresolved compound-specific primary publication attribution (`BindingDB record identified; compound-specific primary publication attribution unresolved`). |
| `REC-027` | `Quercetin–SIRT1` | `Unresolved evidence` | `Activity = 60.0 %` at `312.5 uM` (`CHEMBL5227979`) | Target labeled `SIRT1 (unknown origin)` at `312.5 uM` linked to a SIRT6 perspective (`PMID 34213345`); direct human recombinant SIRT1 engagement unverified. |
| `REC-072` | `Baicalein–STAT3` | `Unresolved evidence` | `KD = 19.7 uM` (`PMID 38812197` Chinese SPR) | Chinese-language SPR chip pull-down from multi-herb extract without verified human STAT3 construct in abstract, confounded by upstream direct JAK2 binding (`PMID 38684798`). |
| `REC-062` | `Baicalein–MMP7` | `No evidence found` | `Not reported` | `0` records across ChEMBL (`CHEMBL8260`), BindingDB, PubChem BioAssay, and PubMed. |

### B. Indirect Functional & Expression Evidence Exclusions (`65` Records)

- **Cell-based functional evidence excluded (`30` records):** Measures cellular cytokine release (`TNF`, `IL6`, `IL1B`), NF-kB/HRE/STAT3 pathway reporters (`IKBKB`, `HIF1A`, `STAT3`, including `REC-014` Curcumin–STAT3 ChEMBL reporter `IC50`s), or inflammasome/pathway activation (`NLRP3`, Melatonin `SIRT1`), rather than direct cell-free single-protein target binding (`REC-005`, `REC-006`, `REC-007`, `REC-008`, `REC-010`, `REC-014`, `REC-021`, `REC-022`, `REC-023`, `REC-024`, `REC-025`, `REC-026`, `REC-029`, `REC-035`, `REC-036`, `REC-037`, `REC-038`, `REC-039`, `REC-040`, `REC-044`, `REC-050`, `REC-051`, `REC-052`, `REC-054`, `REC-056`, `REC-064`, `REC-065`, `REC-066`, `REC-067`, `REC-068`).
- **Gene-expression evidence excluded (`35` records):** Measures mRNA/protein/secretion expression regulation (`ADAMTS5`, `MMP7`, non-direct `MMP13` [`REC-020`, `REC-034`, `REC-049`, `REC-063`], `SOX9`, `COL2A1`, `ACAN`, Curcumin/Baicalein `SIRT1`, Melatonin `IKBKB`/`HIF1A`/`STAT3`, Baicalein `HIF1A`), which cannot be converted into direct ligand–target associations (`REC-001`, `REC-002`, `REC-003`, `REC-011`, `REC-012`, `REC-015`, `REC-016`, `REC-017`, `REC-018`, `REC-020`, `REC-028`, `REC-030`, `REC-031`, `REC-032`, `REC-033`, `REC-034`, `REC-043`, `REC-045`, `REC-046`, `REC-047`, `REC-048`, `REC-049`, `REC-053`, `REC-055`, `REC-057`, `REC-058`, `REC-059`, `REC-060`, `REC-061`, `REC-063`, `REC-069`, `REC-070`, `REC-071`, `REC-073`, `REC-074`).
