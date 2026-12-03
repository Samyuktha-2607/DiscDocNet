# DiscDockNet Positive-Control Redocking Validation Report

**Validation Timestamp:** 2026-12-03 05:43:39 UTC  
**Docking Engine:** AutoDock 4.2.6 (`autogrid4` + `autodock4`, WSL2 Ubuntu `amd64`, `ga_run 20`, `ga_num_evals 2500000`, `spacing 0.375 Å`)  
**RMSD Method:** Symmetry-aware heavy-atom RMSD (`RDKit rdMolAlign.CalcRMS` via `Meeko` PDBQT reconstruction; verified `0.0000 Å` zero-error baseline against crystal `.sdf` files).  
**Project Nutraceutical Runs:** **NOT STARTED** (positive-control validation only).

---

## 1. Executive Summary

- **Targets Evaluated:** 9 initial approved receptor structures
- **Suitable Small-Molecule Reference Controls Redocked:** **8 / 9** (`ADAMTS5`, `MMP13`, `TNF`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`, `STAT3`)
- **Targets Without Small-Molecule Control:** **1 / 9** (`MMP7 / 7WXX` — co-crystallized ligand is a 7-residue synthetic peptide, marked `not_validated_by_redocking`)
- **Passed Criterion (`RMSD ≤ 2.0 Å` on best-scoring pose):** **5 / 8**
- **Borderline (`2.0 Å < RMSD ≤ 3.0 Å`):** **0 / 8**
- **Failed (`RMSD > 3.0 Å`):** **3 / 8**

---

## 2. Redocking Results Table

| Target (`PDB`) | Ref. Ligand (`TORSDOF`) | Best Score (kcal/mol) | Best-Pose RMSD (Å) | Min RMSD Across 20 Runs (Å) | Criterion (`≤ 2.0 Å`) | Validation Status |
|---|---|---:|---:|---:|---|---|
| **ADAMTS5** (`6YJM`) | `OU5` (6) | -9.64 | 8.560 | 1.486 | **FAIL** | `failed_rmsd_above_threshold` |
| **MMP7** (`7WXX`) | `Chain B (7-aa peptide)` (-) | - | - | - | **N/A** | `not_validated_by_redocking` |
| **MMP13** (`2OW9`) | `SP6` (6) | -12.91 | 0.822 | 0.531 | **PASS** | `validated_passed` |
| **TNF** (`2AZ5`) | `307` (9) | -7.73 | 6.743 | 3.817 | **FAIL** | `failed_rmsd_above_threshold` |
| **IL1B** (`8C3U`) | `T9C` (8) | -10.32 | 0.697 | 0.536 | **PASS** | `validated_passed` |
| **IKBKB** (`4KIK`) | `KSA` (3) | -12.36 | 0.434 | 0.381 | **PASS** | `validated_passed` |
| **NLRP3** (`9HG4`) | `A1IUG` (6) | -10.65 | 0.481 | 0.473 | **PASS** | `validated_passed` |
| **SIRT1** (`4I5I`) | `4I5` (1) | -10.60 | 0.445 | 0.338 | **PASS** | `validated_passed` |
| **STAT3** (`6NJS`) | `KQV` (16) | -7.70 | 4.472 | 4.472 | **FAIL** | `failed_rmsd_above_threshold` |

---

## 3. Pose & Structural Contact Comparison

- **ADAMTS5 (`6YJM`, `OU5`):** Best score = `-9.64 kcal/mol`, Best-pose RMSD = `8.560 Å` (minimum sampled RMSD = `1.486 Å` at `-9.57 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **2 / 9** crystal contacts (A:ARG437.O, A:GLU411.OE2).
  - *Metal coordination (≤ 3.0 Å):* Crystal `['A:ZN501(N 2.06A)', 'A:ZN501(O 2.93A)']` vs. Best docked `['A:ZN501(N 2.98A)']`.
- **MMP13 (`2OW9`, `SP6`):** Best score = `-12.91 kcal/mol`, Best-pose RMSD = `0.822 Å` (minimum sampled RMSD = `0.531 Å` at `-12.64 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **6 / 8** crystal contacts (A:MET232.N, A:MET232.O, A:THR224.N, A:THR224.O, A:THR226.N, A:THR226.OG1).
- **TNF (`2AZ5`, `307`):** Best score = `-7.73 kcal/mol`, Best-pose RMSD = `6.743 Å` (minimum sampled RMSD = `3.817 Å` at `-6.43 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **0 / 4** crystal contacts (none).
- **IL1B (`8C3U`, `T9C`):** Best score = `-10.32 kcal/mol`, Best-pose RMSD = `0.697 Å` (minimum sampled RMSD = `0.536 Å` at `-9.72 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **6 / 7** crystal contacts (A:ASN102.ND2, A:GLU50.OE2, A:LYS93.O, A:LYS97.NZ, A:MET95.N, A:MET95.O).
- **IKBKB (`4KIK`, `KSA`):** Best score = `-12.36 kcal/mol`, Best-pose RMSD = `0.434 Å` (minimum sampled RMSD = `0.381 Å` at `-12.29 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **5 / 6** crystal contacts (B:CYS99.N, B:GLU149.O, B:GLU97.O, B:GLY22.N, B:LEU21.O).
- **NLRP3 (`9HG4`, `A1IUG`):** Best score = `-10.65 kcal/mol`, Best-pose RMSD = `0.481 Å` (minimum sampled RMSD = `0.473 Å` at `-10.40 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **7 / 7** crystal contacts (A:ALA228.N, A:ALA228.O, A:ARG351.NE, A:ARG351.NH1, A:ARG578.NH1, A:ARG578.NH2).
- **SIRT1 (`4I5I`, `4I5`):** Best score = `-10.60 kcal/mol`, Best-pose RMSD = `0.445 Å` (minimum sampled RMSD = `0.338 Å` at `-10.60 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **4 / 4** crystal contacts (A:ASP348.N, A:ASP348.OD2, A:GLN345.O, A:ILE347.N).
- **STAT3 (`6NJS`, `KQV`):** Best score = `-7.70 kcal/mol`, Best-pose RMSD = `4.472 Å` (minimum sampled RMSD = `4.472 Å` at `-7.70 kcal/mol`). Shared polar receptor contacts (≤ 3.5 Å): **7 / 12** crystal contacts (A:ARG609.NH2, A:GLU612.N, A:GLU638.N, A:SER611.OG, A:SER613.N, A:SER613.OG).

### Structural Context Interpretation
- **High-Precision Reproduction (`MMP13`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`):** All five targets achieved `< 0.85 Å` heavy-atom RMSD on Pose #1 and reproduced `75%–100%` of crystal polar contacts (including `NLRP3` with preserved `ADP` and `SIRT1` with preserved `NAD`), validating both receptor preparation and grid definitions.
- **`ADAMTS5` (`6YJM`, `OU5`):** AutoDock4 *did* sample the native binding mode (`1.486 Å` at `-9.57 kcal/mol`), only `0.07 kcal/mol` behind the inverted Pose #1 (`8.560 Å` at `-9.64 kcal/mol`). Because `OU5` directly chelates `ZN501` (`2.06 Å`), standard `AD4` electrostatics slightly under-penalized the flipped orientation relative to zinc coordination (which specialized `AutoDock4Zn` pseudo-atom potentials address).
- **`TNF` (`2AZ5`, `307`):** Ligand `307` (`TORSDOF=9`, 40 heavy atoms) binds in a wide hydrophobic dimer-interface cleft (`0/4` shared polar contacts) adjacent to `50` missing loop residues in `2AZ5`, making rigid-receptor scoring poorly discriminating.
- **`STAT3` (`6NJS`, `KQV`):** `KQV` (SD36) is a large 59-heavy-atom peptidomimetic (`TORSDOF=16`, exceeding AutoDock4's optimal `<10` torsion regime); Pose #1 accurately anchors the phosphonate core (`7/12` shared contacts at `ARG609`/`SER611`/`SER613`/`GLU612`) while the solvent-exposed diphenylmethyl tail deviates (`4.472 Å`).

---

## 4. Target Readiness Classification for Nutraceutical Docking

### A. Targets Validated by Positive-Control Redocking (`RMSD ≤ 2.0 Å`)
- **MMP13 (`2OW9`)** — Redocked `SP6` with RMSD **0.822 Å** (`-12.91 kcal/mol`).
- **IL1B (`8C3U`)** — Redocked `T9C` with RMSD **0.697 Å** (`-10.32 kcal/mol`).
- **IKBKB (`4KIK`)** — Redocked `KSA` with RMSD **0.434 Å** (`-12.36 kcal/mol`).
- **NLRP3 (`9HG4`)** — Redocked `A1IUG` with RMSD **0.481 Å** (`-10.65 kcal/mol`).
- **SIRT1 (`4I5I`)** — Redocked `4I5` with RMSD **0.445 Å** (`-10.60 kcal/mol`).

### B. Borderline / Failed Redocking Controls (Inspect Before Including in Docking)
- **ADAMTS5 (`6YJM`)** — Best-pose RMSD **8.560 Å** (min sampled **1.486 Å**, `failed_rmsd_above_threshold`). AutoGrid4=True, AutoDock4=True; Crystal polar contacts=9, Best-pose contacts=10, Shared=2; Metal contacts crystal=['A:ZN501(N 2.06A)', 'A:ZN501(O 2.93A)'] vs docked=['A:ZN501(N 2.98A)']
- **TNF (`2AZ5`)** — Best-pose RMSD **6.743 Å** (min sampled **3.817 Å**, `failed_rmsd_above_threshold`). AutoGrid4=True, AutoDock4=True; Crystal polar contacts=4, Best-pose contacts=2, Shared=0
- **STAT3 (`6NJS`)** — Best-pose RMSD **4.472 Å** (min sampled **4.472 Å**, `failed_rmsd_above_threshold`). AutoGrid4=True, AutoDock4=True; Crystal polar contacts=12, Best-pose contacts=13, Shared=7

### C. Not Validated by Redocking (No Suitable Small-Molecule Control)
- **MMP7 (`7WXX`)** — Co-crystallized inhibitor in 7WXX is a 7-residue synthetic peptide (Chain B), not a small-molecule ligand suitable for AutoDock4 small-molecule redocking.

---

## 5. Generated Artifacts

- **Results CSV:** `datasets/redocking_results.csv`
- **Prepared Reference Ligands:** `datasets/processed/redocking/reference_ligands/`
- **Isolated Redocking Runs (`.gpf`, `.dpf`, `.glg`, `.dlg`):** `datasets/processed/redocking/runs/`
