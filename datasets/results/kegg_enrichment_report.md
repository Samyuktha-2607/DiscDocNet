# DiscDockNet KEGG Pathway Enrichment Analysis Report

**Generated At:** 2026-12-03 07:51:33 UTC  
**Organism:** *Homo sapiens* (`hsapiens`, NCBI Taxon `9606`, KEGG `hsa`)  
**Enrichment Engine & KEGG Release:** g:Profiler `g:GOSt` (`e114_eg62_p19_9dc92ac8`, `KEGG FTP Release 2026-03-15`), verified locally with Python `3.13.2`, SciPy `1.18.1` (`hypergeom` + Benjamini–Hochberg FDR).  
**Threshold:** Benjamini–Hochberg `FDR < 0.05` (`127` tested human KEGG pathways; non-significant rows retained in `kegg_results.csv`).

---

## 1. Identifier Mapping & Background Annotation Coverage

- **Foreground (`14` IVDD targets -> `12` KEGG-annotated):** **`COL2A1, HIF1A, IKBKB, IL1B, IL6, MMP13, MMP7, NLRP3, SIRT1, SOX9, STAT3, TNF`** (`12 / 14`).
- **Unannotated in Human KEGG (`2 / 14`):** **`ACAN, ADAMTS5`** (`ACAN` and `ADAMTS5` lack human KEGG pathway memberships in `KEGG FTP Release 2026-03-15`, so `query_size = 12`).
- **Background (`1,896` unique IVDD protein-coding genes -> `1365` KEGG-annotated):** Only **`1,365 / 1,896` (`72.0%`)** of the custom background genes possess KEGG pathway annotations; `domain_scope = custom_annotated` restricts `N` strictly to these `1,365` annotated genes.
- **KEGG Summary (Primary Background):** `127` pathways tested (`>= 1` overlap), `56` raw `p < 0.05`, **`46` significant at `FDR < 0.05`**, `81` non-significant (`FDR >= 0.05`).

---

## 2. Primary KEGG Pathway Results (Top 25 of 127 Tested)

| KEGG ID | Pathway Name | GeneRatio | BgRatio | Fold Enr. | P-Value | FDR (BH) | Status | Genes |
|---|---|---:|---:|---:|---:|---:|---|---|
| `hsa01523` | Antifolate resistance | 4/12 | 8/1365 | 56.88 | 2.36e-07 | 3.00e-05 | Significant | TNF, IL6, IL1B, IKBKB |
| `hsa05171` | Coronavirus disease - COVID-19 | 6/12 | 84/1365 | 8.12 | 3.12e-05 | 1.35e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3, STAT3 |
| `hsa04625` | C-type lectin receptor signaling pathway | 5/12 | 49/1365 | 11.61 | 3.18e-05 | 1.35e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3 |
| `hsa04659` | Th17 cell differentiation | 5/12 | 62/1365 | 9.17 | 1.02e-04 | 2.54e-03 | Significant | IL6, IL1B, IKBKB, HIF1A, STAT3 |
| `hsa04936` | Alcoholic liver disease | 5/12 | 66/1365 | 8.62 | 1.38e-04 | 2.54e-03 | Significant | TNF, IL6, IL1B, IKBKB, SIRT1 |
| `hsa05135` | Yersinia infection | 5/12 | 66/1365 | 8.62 | 1.38e-04 | 2.54e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3 |
| `hsa04657` | IL-17 signaling pathway | 5/12 | 67/1365 | 8.49 | 1.49e-04 | 2.54e-03 | Significant | MMP13, TNF, IL6, IL1B, IKBKB |
| `hsa05130` | Pathogenic Escherichia coli infection | 5/12 | 68/1365 | 8.36 | 1.60e-04 | 2.54e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3 |
| `hsa04623` | Cytosolic DNA-sensing pathway | 4/12 | 37/1365 | 12.30 | 1.94e-04 | 2.74e-03 | Significant | IL6, IL1B, IKBKB, NLRP3 |
| `hsa05417` | Lipid and atherosclerosis | 6/12 | 121/1365 | 5.64 | 2.55e-04 | 3.23e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3, STAT3 |
| `hsa05332` | Graft-versus-host disease | 3/12 | 17/1365 | 20.07 | 3.30e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B |
| `hsa05133` | Pertussis | 4/12 | 44/1365 | 10.34 | 3.86e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B, NLRP3 |
| `hsa04621` | NOD-like receptor signaling pathway | 5/12 | 82/1365 | 6.94 | 3.93e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3 |
| `hsa05164` | Influenza A | 5/12 | 82/1365 | 6.94 | 3.93e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3 |
| `hsa05321` | Inflammatory bowel disease | 4/12 | 45/1365 | 10.11 | 4.21e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B, STAT3 |
| `hsa05132` | Salmonella infection | 5/12 | 84/1365 | 6.77 | 4.41e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B, IKBKB, NLRP3 |
| `hsa05143` | African trypanosomiasis | 3/12 | 19/1365 | 17.96 | 4.65e-04 | 3.48e-03 | Significant | TNF, IL6, IL1B |
| `hsa04931` | Insulin resistance | 4/12 | 50/1365 | 9.10 | 6.36e-04 | 4.49e-03 | Significant | TNF, IL6, IKBKB, STAT3 |
| `hsa04620` | Toll-like receptor signaling pathway | 4/12 | 54/1365 | 8.43 | 8.57e-04 | 5.73e-03 | Significant | TNF, IL6, IL1B, IKBKB |
| `hsa05142` | Chagas disease | 4/12 | 58/1365 | 7.84 | 1.13e-03 | 7.16e-03 | Significant | TNF, IL6, IL1B, IKBKB |
| `hsa04217` | Necroptosis | 4/12 | 59/1365 | 7.71 | 1.20e-03 | 7.25e-03 | Significant | TNF, IL1B, NLRP3, STAT3 |
| `hsa05163` | Human cytomegalovirus infection | 5/12 | 105/1365 | 5.42 | 1.26e-03 | 7.25e-03 | Significant | TNF, IL6, IL1B, IKBKB, STAT3 |
| `hsa04932` | Non-alcoholic fatty liver disease | 4/12 | 64/1365 | 7.11 | 1.64e-03 | 8.68e-03 | Significant | TNF, IL6, IL1B, IKBKB |
| `hsa05162` | Measles | 4/12 | 64/1365 | 7.11 | 1.64e-03 | 8.68e-03 | Significant | IL6, IL1B, IKBKB, STAT3 |
| `hsa04933` | AGE-RAGE signaling pathway in diabetic complications | 4/12 | 67/1365 | 6.79 | 1.95e-03 | 9.91e-03 | Significant | TNF, IL6, IL1B, STAT3 |

### Canonical IVDD-Relevant Signaling Pathways in Primary Results

- **`hsa04657` IL-17 signaling pathway:** `5/12` (`BgRatio 67/1365`), `P = 1.49e-04`, **`FDR = 2.54e-03`** (`Significant`), Genes: `MMP13, TNF, IL6, IL1B, IKBKB`.
- **`hsa04625` C-type lectin receptor signaling pathway:** `5/12` (`BgRatio 49/1365`), `P = 3.18e-05`, **`FDR = 1.35e-03`** (`Significant`), Genes: `TNF, IL6, IL1B, IKBKB, NLRP3`.
- **`hsa04621` NOD-like receptor signaling pathway:** `5/12` (`BgRatio 82/1365`), `P = 3.93e-04`, **`FDR = 3.48e-03`** (`Significant`), Genes: `TNF, IL6, IL1B, IKBKB, NLRP3`.
- **`hsa04668` TNF signaling pathway:** `4/12` (`BgRatio 76/1365`), `P = 3.13e-03`, **`FDR = 1.33e-02`** (`Significant`), Genes: `TNF, IL6, IL1B, IKBKB`.
- **`hsa04064` NF-kappa B signaling pathway:** `3/12` (`BgRatio 55/1365`), `P = 1.05e-02`, **`FDR = 3.18e-02`** (`Significant`), Genes: `TNF, IL1B, IKBKB`.
- **`hsa04066` HIF-1 signaling pathway:** `3/12` (`BgRatio 69/1365`), `P = 1.96e-02`, **`FDR = 5.08e-02`** (`Not Significant`), Genes: `IL6, HIF1A, STAT3`.
- **`hsa04620` Toll-like receptor signaling pathway:** `4/12` (`BgRatio 54/1365`), `P = 8.57e-04`, **`FDR = 5.73e-03`** (`Significant`), Genes: `TNF, IL6, IL1B, IKBKB`.

---

## 3. Secondary Sensitivity Comparison: Full Annotated Human KEGG Universe (Separate)

- Under g:Profiler's full annotated human KEGG universe (`N = 8716` pathways-annotated genes, `query_size = 12`), **`74` / `127`** pathways pass `FDR < 0.05` (top: `hsa05417` *Lipid and atherosclerosis*, `FDR = 4.55e-06`; `hsa04657` *IL-17 signaling pathway*, `FDR = 4.55e-06`).

---

## 4. Scientific Limitations & Interpretation

1. **Shared Inflammatory Gene Cassettes Drive Disease/Infection Labels:** Top KEGG hits such as `hsa01523` (*Antifolate resistance*, `4/12` via `TNF, IL1B, IL6, IKBKB`), `hsa05171` (*COVID-19*), and *Alcoholic liver disease* appear because KEGG annotates shared NF-κB / pro-inflammatory cytokine modules across diverse pathology maps. They do **not** imply antifolate pharmacology or infectious etiology in IVDD.
2. **Incomplete KEGG Coverage of ECM Targets:** `ACAN` and `ADAMTS5`—central aggrecan/proteoglycan remodeling genes in IVDD—are **not** annotated in human KEGG (`query_size = 12/14`), so KEGG enrichment under-represents aggrecanase catabolism relative to `GO:BP` (`8/14` in `GO:0030198` *extracellular matrix organization*).
3. **Exploratory Hypothesis Generation Only:** Pathway enrichment on `12` KEGG-annotated targets does not constitute experimental evidence of pathway activation or inhibition.

---

## 5. Generated KEGG Deliverables

- `datasets/results/kegg_results.csv` (`127` tested human KEGG pathways under the `1,365`-gene annotated IVDD background)
- `datasets/results/kegg_pathway_dotplot.png` & `.svg`
- `datasets/results/enrichment_summary_overview.png` & `.svg`