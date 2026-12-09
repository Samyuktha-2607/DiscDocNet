# DiscDockNet Gene Ontology (GO) Enrichment Analysis Report

**Generated At:** 2026-12-03 07:51:33 UTC  
**Organism:** *Homo sapiens* (`hsapiens`, NCBI Taxon `9606`, GRCh38.p14)  
**Enrichment Engine & Annotation Version:** g:Profiler `g:GOSt` (`e114_eg62_p19_9dc92ac8`, `annotations: BioMart | classes: releases/2026-01-23`), verified with Python `3.13.2`, SciPy `1.18.1` (`hypergeom` + Benjamini–Hochberg `false_discovery_control`), pandas `3.1.2`  
**Method & Threshold:** One-sided hypergeometric over-representation test (`domain_scope = custom_annotated`) with Benjamini–Hochberg FDR correction (`FDR < 0.05`; non-significant terms retained in `go_results.csv`).

---

## 1. Input Gene Set, Background Universe & Mapping Audit

- **Primary Foreground (`14` genes from `datasets/processed/proteins.csv`):** `ADAMTS5, MMP7, MMP13, TNF, IL6, IL1B, IKBKB, NLRP3, HIF1A, SIRT1, SOX9, STAT3, COL2A1, ACAN` (`14 / 14` mapped to unique human Ensembl IDs; `0` unmapped).
- **Custom Background (`open_targets_MONDO_0011385_associations.tsv`):** `2,042` raw IVDD rows -> excluded `62` non-coding/pseudogene rows -> `1,980` `protein_coding` rows -> collapsed `84` duplicate gene-symbol rows -> **`1,896` unique protein-coding genes** (`0` unmapped in g:Profiler; `14 / 14` foreground genes verified inside the `1,896` background).
- **Effective Annotated Background Universe per GO Domain (Custom Annotated Scope):**
  - **Biological Process (`GO:BP`):** `14 / 14` foreground annotated | **`1,865 / 1,896`** background genes annotated (`2,360` tested terms; `1,152` raw `p < 0.05`; **`546` significant at `FDR < 0.05`**).
  - **Molecular Function (`GO:MF`):** `14 / 14` foreground annotated | **`1,877 / 1,896`** background genes annotated (`217` tested terms; `61` raw `p < 0.05`; **`0` significant at `FDR < 0.05`**; lowest FDR `= 0.1306`).
  - **Cellular Component (`GO:CC`):** `14 / 14` foreground annotated | **`1,892 / 1,896`** background genes annotated (`132` tested terms; `21` raw `p < 0.05`; **`0` significant at `FDR < 0.05`**; lowest FDR `= 0.0756`).

---

## 2. Primary GO Enrichment Results (1,896-Gene IVDD Background)

### A. Biological Process (`GO:BP` — 546 Terms Pass `FDR < 0.05`; Top 15 Shown)

| GO ID | Term Name | GeneRatio | BgRatio | Fold Enr. | P-Value | FDR (BH) | Status | Genes |
|---|---|---:|---:|---:|---:|---:|---|---|
| `GO:0010573` | vascular endothelial growth factor production | 5/14 | 22/1865 | 30.28 | 2.63e-07 | 3.41e-04 | Significant | TNF, IL6, IL1B, HIF1A, STAT3 |
| `GO:0030198` | extracellular matrix organization | 8/14 | 122/1865 | 8.74 | 5.78e-07 | 3.41e-04 | Significant | ADAMTS5, MMP7, MMP13, TNF, IL6, SOX9, COL2A1, ACAN |
| `GO:0043062` | extracellular structure organization | 8/14 | 122/1865 | 8.74 | 5.78e-07 | 3.41e-04 | Significant | ADAMTS5, MMP7, MMP13, TNF, IL6, SOX9, COL2A1, ACAN |
| `GO:0045229` | external encapsulating structure organization | 8/14 | 122/1865 | 8.74 | 5.78e-07 | 3.41e-04 | Significant | ADAMTS5, MMP7, MMP13, TNF, IL6, SOX9, COL2A1, ACAN |
| `GO:0002534` | cytokine production involved in inflammatory response | 5/14 | 33/1865 | 20.18 | 2.27e-06 | 7.81e-04 | Significant | TNF, IL6, IKBKB, HIF1A, STAT3 |
| `GO:1900015` | regulation of cytokine production involved in inflammatory response | 5/14 | 33/1865 | 20.18 | 2.27e-06 | 7.81e-04 | Significant | TNF, IL6, IKBKB, HIF1A, STAT3 |
| `GO:1900017` | positive regulation of cytokine production involved in inflammatory response | 4/14 | 15/1865 | 35.52 | 2.59e-06 | 7.81e-04 | Significant | TNF, IL6, HIF1A, STAT3 |
| `GO:0050830` | defense response to Gram-positive bacterium | 5/14 | 34/1865 | 19.59 | 2.65e-06 | 7.81e-04 | Significant | MMP7, TNF, IL6, IL1B, NLRP3 |
| `GO:0048708` | astrocyte differentiation | 5/14 | 38/1865 | 17.53 | 4.70e-06 | 1.23e-03 | Significant | TNF, IL6, IL1B, SOX9, STAT3 |
| `GO:0010575` | positive regulation of vascular endothelial growth factor production | 4/14 | 18/1865 | 29.60 | 5.74e-06 | 1.23e-03 | Significant | IL6, IL1B, HIF1A, STAT3 |
| `GO:0090594` | inflammatory response to wounding | 4/14 | 18/1865 | 29.60 | 5.74e-06 | 1.23e-03 | Significant | TNF, IL6, HIF1A, STAT3 |
| `GO:0071347` | cellular response to interleukin-1 | 5/14 | 43/1865 | 15.49 | 8.83e-06 | 1.64e-03 | Significant | IL6, IL1B, IKBKB, HIF1A, SOX9 |
| `GO:0010574` | regulation of vascular endothelial growth factor production | 4/14 | 20/1865 | 26.64 | 9.01e-06 | 1.64e-03 | Significant | IL6, IL1B, HIF1A, STAT3 |
| `GO:0002532` | production of molecular mediator involved in inflammatory response | 5/14 | 44/1865 | 15.14 | 9.92e-06 | 1.67e-03 | Significant | TNF, IL6, IKBKB, HIF1A, STAT3 |
| `GO:0048871` | multicellular organismal-level homeostasis | 9/14 | 255/1865 | 4.70 | 1.57e-05 | 2.40e-03 | Significant | ADAMTS5, TNF, IL6, IL1B, HIF1A, SIRT1, SOX9, STAT3, COL2A1 |

### B. Molecular Function (`GO:MF` — 0 Terms Pass `FDR < 0.05`; Top 10 Exploratory Shown)

> **Zero terms in `GO:MF` pass `FDR < 0.05`** under the study-matched `1,896`-gene IVDD protein-coding background (minimum FDR `= 0.1306`). This occurs because metallopeptidase and transcription-factor binding functions are already broadly represented in the `1,896`-gene IVDD background.

| GO ID | Term Name | GeneRatio | BgRatio | Fold Enr. | P-Value | FDR (BH) | Status | Genes |
|---|---|---:|---:|---:|---:|---:|---|---|
| `GO:0004222` | metalloendopeptidase activity | 3/14 | 32/1877 | 12.57 | 1.44e-03 | 1.31e-01 | Not Significant | ADAMTS5, MMP7, MMP13 |
| `GO:0140297` | DNA-binding transcription factor binding | 5/14 | 130/1877 | 5.16 | 1.78e-03 | 1.31e-01 | Not Significant | NLRP3, HIF1A, SIRT1, SOX9, STAT3 |
| `GO:0043425` | bHLH transcription factor binding | 2/14 | 9/1877 | 29.79 | 1.81e-03 | 1.31e-01 | Not Significant | SIRT1, SOX9 |
| `GO:0008237` | metallopeptidase activity | 3/14 | 39/1877 | 10.31 | 2.58e-03 | 1.40e-01 | Not Significant | ADAMTS5, MMP7, MMP13 |
| `GO:0008134` | transcription factor binding | 5/14 | 158/1877 | 4.24 | 4.25e-03 | 1.47e-01 | Not Significant | NLRP3, HIF1A, SIRT1, SOX9, STAT3 |
| `GO:0043565` | sequence-specific DNA binding | 6/14 | 241/1877 | 3.34 | 5.16e-03 | 1.47e-01 | Not Significant | TNF, NLRP3, HIF1A, SIRT1, SOX9, STAT3 |
| `GO:0019901` | protein kinase binding | 5/14 | 177/1877 | 3.79 | 6.96e-03 | 1.47e-01 | Not Significant | IKBKB, HIF1A, SIRT1, SOX9, STAT3 |
| `GO:0043398` | HLH domain binding | 1/14 | 1/1877 | 134.07 | 7.46e-03 | 1.47e-01 | Not Significant | SIRT1 |
| `GO:0140610` | RNA sequestering activity | 1/14 | 1/1877 | 134.07 | 7.46e-03 | 1.47e-01 | Not Significant | STAT3 |
| `GO:0160011` | NAD-dependent protein decrotonylase activity | 1/14 | 1/1877 | 134.07 | 7.46e-03 | 1.47e-01 | Not Significant | SIRT1 |

### C. Cellular Component (`GO:CC` — 0 Terms Pass `FDR < 0.05`; Top 10 Exploratory Shown)

> **Zero terms in `GO:CC` pass `FDR < 0.05`** under the `1,896`-gene IVDD protein-coding background (minimum FDR `= 0.0756` for `GO:0031012` *extracellular matrix* and `GO:0030312` *external encapsulating structure*).

| GO ID | Term Name | GeneRatio | BgRatio | Fold Enr. | P-Value | FDR (BH) | Status | Genes |
|---|---|---:|---:|---:|---:|---:|---|---|
| `GO:0030312` | external encapsulating structure | 5/14 | 119/1892 | 5.68 | 1.15e-03 | 7.56e-02 | Not Significant | ADAMTS5, MMP7, MMP13, COL2A1, ACAN |
| `GO:0031012` | extracellular matrix | 5/14 | 119/1892 | 5.68 | 1.15e-03 | 7.56e-02 | Not Significant | ADAMTS5, MMP7, MMP13, COL2A1, ACAN |
| `GO:0000791` | euchromatin | 2/14 | 15/1892 | 18.02 | 5.05e-03 | 1.95e-01 | Not Significant | HIF1A, SIRT1 |
| `GO:0005585` | collagen type II trimer | 1/14 | 1/1892 | 135.14 | 7.40e-03 | 1.95e-01 | Not Significant | COL2A1 |
| `GO:0031021` | interphase microtubule organizing center | 1/14 | 1/1892 | 135.14 | 7.40e-03 | 1.95e-01 | Not Significant | NLRP3 |
| `GO:0005896` | interleukin-6 receptor complex | 1/14 | 2/1892 | 67.57 | 1.47e-02 | 2.42e-01 | Not Significant | IL6 |
| `GO:0033553` | rDNA heterochromatin | 1/14 | 2/1892 | 67.57 | 1.47e-02 | 2.42e-01 | Not Significant | SIRT1 |
| `GO:0061773` | eNoSc complex | 1/14 | 2/1892 | 67.57 | 1.47e-02 | 2.42e-01 | Not Significant | SIRT1 |
| `GO:0005604` | basement membrane | 2/14 | 28/1892 | 9.65 | 1.72e-02 | 2.42e-01 | Not Significant | COL2A1, ACAN |
| `GO:0035098` | ESC/E(Z) complex | 1/14 | 3/1892 | 45.05 | 2.20e-02 | 2.42e-01 | Not Significant | SIRT1 |

---

## 3. Secondary Sensitivity Comparison: Full Annotated Human Proteome (Kept Strictly Separate)

For transparency, the `14`-gene foreground was separately tested against g:Profiler's full annotated *Homo sapiens* background (`GO:BP = 20,972`, `GO:MF = 20,208`, `GO:CC = 22,155`). These genome-wide p-values/FDRs are **not** combined with the primary `1,896`-gene results:

- **`GO:BP` (`N = 20,972`):** `1,786` terms `FDR < 0.05` (top: `GO:0043062` *extracellular structure organization*, `FDR = 4.44e-09`).
- **`GO:MF` (`N = 20,208`):** `86` terms `FDR < 0.05` (top: `GO:0005102` *signaling receptor binding*, `FDR = 1.42e-03`).
- **`GO:CC` (`N = 22,155`):** `27` terms `FDR < 0.05` (top: `GO:0031012` *extracellular matrix*, `FDR = 9.75e-05`).

---

## 4. Scientific Limitations & Interpretation

1. **Small Foreground Set (`N = 14`):** Hypergeometric testing on `14` curated genes has limited statistical power and high overlap sensitivity; single-gene additions (`k = 1`) in tiny terms can yield low raw p-values that correctly fail BH FDR.
2. **Curated Selection Bias:** Because the `14` targets were pre-selected for known roles in IVDD ECM remodeling and inflammation, enrichment reflects the composition of the target panel rather than an unbiased genome-wide discovery screen.
3. **No Causal Proof:** GO enrichment identifies shared biological annotations and does not establish causal disease mechanisms or experimental activation/inhibition.

---

## 5. Generated GO Deliverables

- `datasets/results/go_results.csv` (`2,709` tested GO terms across BP, MF, CC under the primary `1,896`-gene IVDD background)
- `datasets/results/go_bp_dotplot.png` & `.svg`, `go_mf_dotplot.png` & `.svg`, `go_cc_dotplot.png` & `.svg`, `enrichment_summary_overview.png` & `.svg`