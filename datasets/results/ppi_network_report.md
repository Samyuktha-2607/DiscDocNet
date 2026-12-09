# DiscDockNet Protein–Protein Interaction (PPI) Network & Hub Gene Analysis Report

**Generated At:** 2026-12-03 07:11:46 UTC  
**Software Environment:** Python `3.13.2`, NumPy `2.5.5`, SciPy `1.18.1`, pandas `3.1.2`  
**PPI Source:** STRING v12 (`https://string-db.org/api/tsv/network`, Species `Homo sapiens` / NCBI Taxon `9606`, confidence threshold `required_score = 400` / `0.400`, retrieved `2026-12-02T17:31:38Z`)  
**Target Core:** 14 verified human IVDD targets (`datasets/processed/proteins.csv`), cross-referenced against `open_targets_ivdd_14_targets.tsv` (`MONDO_0011385`), `open_targets_MONDO_0011385_associations.tsv` (`2,042` broader IVDD-associated targets), and DisGeNET (`search_result_C0158266.tsv`, `10` curated genes).

---

## 1. Dataset Validation & Identifier Mapping

- **Target Completeness:** **14 / 14** targets from `proteins.csv` resolved cleanly to unique human `9606.ENSP*` STRING identifiers (`0` missing targets, `0` unmapped identifiers).
- **Edge Integrity:** **69 / 69** interactions validated (`0` self-loops, `0` duplicate undirected edges, `0` identifier mismatches).
- **Disease Context Separation:** All `14` core targets are present in the broader `2,042`-gene Open Targets IVDD dataset (`MONDO_0011385`), while `proteins.csv` (the 14-target core) is kept strictly separate. Among DisGeNET's top `10` curated genes (`search_result_C0158266.tsv`), `4` overlap with the 14-target core (`ACAN, IL1B, IL6, TNF`) and `6` lie outside the 14-target core (`BMP7, GDF5, MMP3, TGFB1, VDR, VEGFA`).

### Evidence-Channel Dissection (Experimental vs. Predicted Associations)

STRING combined scores integrate multiple heterogeneous channels. **STRING edges must not be interpreted as confirmed direct physical bindings unless supported by experimental evidence (`escore > 0`).** Across the 69 edges:

- **Experimentally Determined (`escore > 0`):** **34 / 69 (49.3%)** edges (e.g., `TNF–IKBKB` `escore=0.999`, `STAT3–HIF1A` `escore=0.976`, `SIRT1–STAT3` `escore=0.802`, `SIRT1–HIF1A` `escore=0.802`, `STAT3–IL6` `escore=0.784`, `ADAMTS5–ACAN` `escore=0.780`, `MMP7–MMP13` `escore=0.770`, `IL1B–STAT3` `escore=0.626`, `MMP13–COL2A1` `escore=0.562`, `SOX9–COL2A1` `escore=0.525`, `IL1B–IL6` `escore=0.524`, `IL6–TNF` `escore=0.517`, `IL1B–NLRP3` `escore=0.502`).
- **Curated Database Annotated (`dscore > 0`):** **13 / 69 (18.8%)** edges.
- **Co-expression (`ascore > 0`):** **43 / 69 (62.3%)** edges.
- **Text-mining (`tscore > 0`):** **69 / 69 (100.0%)** edges.
- **No Experimental Support (`escore = 0`):** **35 / 69 (50.7%)** edges are supported exclusively by predicted/literature channels (`dscore`, `ascore`, and/or `tscore`), including **14 / 69** edges driven solely by text-mining (`tscore > 0`, all other channels `0`).

---

## 2. Global Network Topology

| Metric | Value |
|---|---:|
| Nodes ($N$) | **14** |
| Undirected Edges ($E$) | **69** |
| Connected Components | **1** (fully connected) |
| Network Density | **0.7582** |
| Average Degree ($\bar{k}$) | **9.857** |
| Network Diameter | **2** |
| Average Shortest Path Length | **1.2418** |
| Global Transitivity / Avg. Clustering Coefficient | **0.8127** / **0.8587** |
| Maximal Cliques Enumerated (size ≥ 2) | **7** (largest clique size: **8**) |
| Combined Score Range (Min / Median / Max) | **0.405** / **0.737** / **0.999** |

---

## 3. Centrality Methods & Mathematical Definitions

- **Degree Centrality:** $k_v = |N(v)|$ and normalized $C_D(v) = \frac{k_v}{N - 1}$.
- **Betweenness Centrality (Brandes, unweighted normalized):** $C_B(v) = \frac{2}{(N-1)(N-2)} \sum_{s \neq v \neq t} \frac{\sigma_{st}(v)}{\sigma_{st}}$.
- **Closeness Centrality (normalized):** $C_C(v) = \frac{N-1}{\sum_{u \neq v} d(v, u)}$.
- **Maximum Clique Centrality (cytoHubba MCC; Chin et al., 2014):** $MCC(v) = \sum_{C \in S(v)} (|C| - 1)!$, summed over all maximal cliques $C$ containing node $v$ via exact Bron–Kerbosch enumeration.
- **Local Clustering Coefficient:** $C(v) = \frac{2 e_v}{k_v (k_v - 1)}$.
- **Consensus Ranking:** Mean rank across `{MCC, Degree, Betweenness, Closeness}` (ties broken sequentially by `MCC`, `Degree`, `Betweenness`, then symbol). Consensus score displayed in the web table equals `15.0 - mean_rank` (higher = stronger multi-method consensus).

---

## 4. Hub Gene Rankings Across All 14 IVDD Targets

| Consensus Rank | Gene | Degree ($k$) [Rank] | MCC Score [Rank] | Betweenness [Rank] | Closeness [Rank] | Clustering | Mean Rank | Exp. Edges | Docking Validated |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---|
| **#1** | **IL1B** | 13 [#1] | 26,640 [#1] | 0.0547 [#1] | 1.0000 [#1] | 0.7179 | 1.00 | 7/13 | Yes |
| **#2** | **IL6** | 13 [#1] | 26,640 [#1] | 0.0547 [#1] | 1.0000 [#1] | 0.7179 | 1.00 | 4/13 | No |
| **#3** | **TNF** | 13 [#1] | 26,640 [#1] | 0.0547 [#1] | 1.0000 [#1] | 0.7179 | 1.00 | 6/13 | No |
| **#4** | **SIRT1** | 11 [#4] | 20,160 [#5] | 0.0257 [#4] | 0.8667 [#4] | 0.8000 | 4.25 | 10/11 | Yes |
| **#5** | **MMP13** | 11 [#4] | 21,600 [#4] | 0.0209 [#6] | 0.8667 [#4] | 0.8182 | 4.50 | 4/11 | Yes |
| **#6** | **HIF1A** | 11 [#4] | 16,560 [#7] | 0.0241 [#5] | 0.8667 [#4] | 0.8000 | 5.00 | 5/11 | No |
| **#7** | **SOX9** | 10 [#7] | 20,160 [#5] | 0.0121 [#9] | 0.8125 [#7] | 0.8667 | 7.00 | 4/10 | No |
| **#8** | **ACAN** | 10 [#7] | 15,840 [#8] | 0.0146 [#8] | 0.8125 [#7] | 0.8444 | 7.50 | 2/10 | No |
| **#9** | **STAT3** | 10 [#7] | 10,800 [#9] | 0.0173 [#7] | 0.8125 [#7] | 0.8222 | 7.50 | 7/10 | No |
| **#10** | **ADAMTS5** | 8 [#10] | 10,080 [#10] | 0.0018 [#10] | 0.7222 [#10] | 0.9643 | 10.00 | 5/8 | No |
| **#11** | **COL2A1** | 7 [#11] | 5,040 [#11] | 0.0000 [#12] | 0.6842 [#11] | 1.0000 | 11.25 | 4/7 | No |
| **#12** | **IKBKB** | 7 [#11] | 5,040 [#11] | 0.0000 [#12] | 0.6842 [#11] | 1.0000 | 11.25 | 4/7 | Yes |
| **#13** | **NLRP3** | 7 [#11] | 5,040 [#11] | 0.0000 [#12] | 0.6842 [#11] | 1.0000 | 11.25 | 3/7 | Yes |
| **#14** | **MMP7** | 7 [#11] | 1,440 [#14] | 0.0016 [#11] | 0.6842 [#11] | 0.9524 | 11.75 | 3/7 | No |

### Consensus Top 5 Hub Genes

1. **IL1B** (Interleukin-1 beta) — Consensus Rank `#1` (Mean Rank `1.00`): Degree `13` (`#1`), MCC `26,640` (`#1`), Betweenness `0.0547` (`#1`), Closeness `1.0000` (`#1`); `7/13` edges have STRING experimental support (`escore > 0`).
2. **IL6** (Interleukin-6) — Consensus Rank `#2` (Mean Rank `1.00`): Degree `13` (`#1`), MCC `26,640` (`#1`), Betweenness `0.0547` (`#1`), Closeness `1.0000` (`#1`); `4/13` edges have STRING experimental support (`escore > 0`).
3. **TNF** (Tumor necrosis factor (TNF-alpha)) — Consensus Rank `#3` (Mean Rank `1.00`): Degree `13` (`#1`), MCC `26,640` (`#1`), Betweenness `0.0547` (`#1`), Closeness `1.0000` (`#1`); `6/13` edges have STRING experimental support (`escore > 0`).
4. **SIRT1** (NAD-dependent protein deacetylase sirtuin-1) — Consensus Rank `#4` (Mean Rank `4.25`): Degree `11` (`#4`), MCC `20,160` (`#5`), Betweenness `0.0257` (`#4`), Closeness `0.8667` (`#4`); `10/11` edges have STRING experimental support (`escore > 0`).
5. **MMP13** (Collagenase 3 (Matrix metalloproteinase-13)) — Consensus Rank `#5` (Mean Rank `4.50`): Degree `11` (`#4`), MCC `21,600` (`#4`), Betweenness `0.0209` (`#6`), Closeness `0.8667` (`#4`); `4/11` edges have STRING experimental support (`escore > 0`).

---

## 5. Biological Interpretation & Integration with Docking Targets

- **Core Inflammatory & Transcriptional Hub Axis:** `IL1B`, `IL6`, and `TNF` connect to all `13` other proteins (`degree = 13/13`, `MCC = 26,640`, `betweenness = 0.0547`, `closeness = 1.0000`), forming a completely connected cytokine hub core coupled with epigenetic/metabolic regulator `SIRT1` (`k = 11`, `MCC = 20,160`), hypoxia factor `HIF1A` (`k = 11`, `MCC = 16,560`), and `STAT3` (`k = 10`, `MCC = 10,800`).
- **Docking–Network Convergence:** Five targets (`MMP13`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`) passed positive-control redocking (`RMSD ≤ 2.0 Å`) and were docked against all five nutraceuticals. This subset spans top inflammatory/metabolic hubs (`IL1B` degree `13`, `SIRT1` degree `11`), the ECM collagenase bridge `MMP13` (degree `11`), and NF-κB/inflammasome nodes (`IKBKB` degree `7`, `NLRP3` degree `7`).
- **ECM Anabolic/Catabolic Submodule (`SOX9`, `COL2A1`, `ACAN`, `MMP13`, `ADAMTS5`, `MMP7`):** Matrix degradation enzymes (`MMP13`, `ADAMTS5`, `MMP7`) bridge inflammatory cytokines to structural disc components (`COL2A1` degree `7`, `ACAN` degree `10`) and chondrogenic factor `SOX9` (degree `10`).

---

## 6. Scientific Limitations

1. **Small Curated Seed Subgraph (`N = 14`, Density `= 0.7582`):** Because all `14` proteins were pre-selected for shared involvement in IVDD, network density is high (`75.8%`), causing `3` nodes (`IL1B, IL6, TNF`) to tie identically across `Degree`, `Betweenness`, `Closeness`, and `MCC`. Centrality differences among lower-degree nodes (`COL2A1`, `IKBKB`, `NLRP3`, `MMP7`, all `k = 7`) remain numerically modest.
2. **Text-Mining & Co-Citation Bias:** All `69 / 69` edges carry literature text-mining weight (`tscore > 0`), and `35 / 69` (`50.7%`) lack experimental (`escore = 0`) confirmation in STRING. Well-studied cytokines (`TNF`, `IL1B`, `IL6`) naturally accumulate higher co-citation scores in curated subgraphs.
3. **No Direct Proof of Causality or Therapeutic Effect:** High topological rank in STRING identifies co-associated central nodes in prior literature; it does **not** experimentally validate causal disease-driving roles or clinical druggability in intervertebral disc cells.

---

## 7. Generated Output Files

- `datasets/results/ppi_network_report.md` (this report)
- `datasets/results/ppi_results.csv` (`69` normalized STRING edges with channel scores)
- `datasets/results/ppi_network_statistics.csv` (`14` nodes with all graph metrics & evidence counts)
- `datasets/results/hub_gene_analysis.csv` (`70` rankings: `14` genes × `5` methods `Consensus`, `MCC`, `Degree`, `Betweenness`, `Closeness`)
- `datasets/results/ppi_network_visualization.svg` and `datasets/results/ppi_network_visualization.png`