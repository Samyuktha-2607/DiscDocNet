# DiscDockNet Comprehensive Molecular Docking Audit Report

**Audit Date:** 2026-12-03T12:30+05:30 (`07:00 UTC`)  
**Scope:** Independent verification of all 25 approved nutraceutical docking runs (`5 validated targets × 5 compounds`), raw AutoDock 4.2.6 / AutoGrid 4.2.6 logs, best-pose PDBQT structures, 300 geometric interaction rows, configurations/manifests, SQLite database records, and live FastAPI/React endpoints — **without modifying any original docking results**.

---

## Executive Readiness Verdict

> **READY FOR INCLUSION IN THE ACADEMIC PROJECT (WITH DOCUMENTED METHODOLOGICAL & HOUSEKEEPING CAVEATS)**
>
> All **25 / 25** docking logs (`*.dlg`), grid logs (`*.glg`), and best-pose coordinate files (`*_best_pose.pdbqt`) are complete, physically valid, inside their AutoGrid boxes (`0` outside-box atoms, `0.0 Å` coordinate discrepancy vs `.dlg`), **100% consistent** across raw AutoDock4 logs, CSV deliverables, and `backend/discdocknet.db`, and all **300 / 300** interaction records in `interaction_analysis.csv` match exact 3D geometric calculations. Minor documentation/housekeeping inconsistencies and standard computational docking limitations are cataloged in Sections 6–7 below so they can be disclosed transparently in the manuscript/thesis and fixed cleanly before any future re-runs.

---

## 1. Audit Summary Matrix

| Audit Dimension | Checked | Verified / Passed | Findings / Discrepancies |
|---|---:|---:|---|
| 1. AutoGrid & AutoDock logs (`.glg`, `.dlg`) | 25 runs | **25 / 25** | All show `autogrid4: Successful Completion`, `autodock4: Successful Completion`, `AutoDock 4.2.6`, and `50 / 50` LGA runs |
| 2. Best-pose PDBQT files (`*_best_pose.pdbqt`) | 25 poses | **25 / 25** | `0.0000 Å` max coordinate diff vs `.dlg` DOCKED blocks; `0` atoms outside AutoGrid box; `0` non-metal clashes `< 2.0 Å` |
| 3. Raw DLG ↔ CSV cross-check | 25 rows | **25 / 25** | 100% exact match on `binding_energy`, `inhibition_constant_ki`, `run_number`, `cluster_size`, and `top3_cluster_energies`; `molecular_docking_results.csv` == `docking_results.csv` |
| 4. 3D interaction geometry (`interaction_analysis.csv`) | 300 rows | **300 / 300** | 91 H-bonds (`53` R→L, `38` L→R), `202` hydrophobic/aromatic, `5` NAD cofactor, `2` Zn metal contacts verified within `±0.01 Å` / `±0.1°`; `0` H-bond count mismatches |
| 5. Database parity (`backend/discdocknet.db`) | 25 rows | **25 / 25** | All 25 rows match CSV across all fields + valid `compound_id` / `protein_id` foreign keys; `dataset_uploads` = `1` |
| 6. Live API & frontend stack (`127.0.0.1:8000` + `5173`) | 25 rows | **Live HTTP/API OK** | `/api/dashboard` (`25`, `completed: 25`), `/api/docking` (`25`, `5` per target filter), `/api/search` verified; live headless Chrome DevTools visual check unavailable (Chrome remote debugging inactive) |
| 7. Configuration & manifest hygiene | 45+25 files | **Partially stale upstream** | 4 documentation/manifest items flagged for awareness (Section 6) |

---

## 2. Log, Pose, and Energy Cross-Check Details

Independent raw regex parsing of every `.dlg` under `datasets/results/docking_runs/{COMPOUND}_{GENE}_{PDB_ID}/` confirmed `100%` agreement with `datasets/results/molecular_docking_results.csv`:

| Target (`PDB`) | Compound | Run # | DLG / CSV Energy (kcal/mol) | Est. Ki | C1 Size (/50) | Min Heavy-Atom Receptor–Ligand Dist | Box Containment |
|---|---|---:|---:|---|---:|---:|---|
| `MMP13 (2OW9)` | **Curcumin** | 49 | `-10.59` | `17.37 nM` | `8` | `2.86 Å` (`A:MET232.N`) | All atoms inside |
| `MMP13 (2OW9)` | **Resveratrol** | 31 | `-8.69` | `425.46 nM` | `8` | `1.95 Å` (`A:ZN601.ZN`) | All atoms inside |
| `MMP13 (2OW9)` | **Melatonin** | 12 | `-8.45` | `640.19 nM` | `2` | `1.75 Å` (`A:ZN601.ZN`) | All atoms inside |
| `MMP13 (2OW9)` | **Baicalein** | 19 | `-8.14` | `1.09 uM` | `26` | `2.50 Å` (`A:MET232.O`) | All atoms inside |
| `MMP13 (2OW9)` | **Quercetin** | 27 | `-7.59` | `2.75 uM` | `40` | `2.84 Å` (`A:LYS228.NZ`) | All atoms inside |
| `SIRT1 (4I5I)` | **Curcumin** | 13 | `-10.18` | `34.44 nM` | `16` | `2.69 Å` (`A:VAL412.O`) | All atoms inside |
| `SIRT1 (4I5I)` | **Melatonin** | 42 | `-7.95` | `1.50 uM` | `3` | `2.70 Å` (`A:GLN320.N`) | All atoms inside |
| `SIRT1 (4I5I)` | **Baicalein** | 10 | `-7.60` | `2.67 uM` | `20` | `2.76 Å` (`A:GLN320.NE2`) | All atoms inside |
| `SIRT1 (4I5I)` | **Resveratrol** | 42 | `-7.34` | `4.19 uM` | `16` | `2.61 Å` (`A:GLU315.O`) | All atoms inside |
| `SIRT1 (4I5I)` | **Quercetin** | 41 | `-7.23` | `5.00 uM` | `39` | `2.81 Å` (`A:GLN320.NE2`) | All atoms inside |
| `NLRP3 (9HG4)` | **Curcumin** | 47 | `-8.33` | `787.38 nM` | `7` | `2.66 Å` (`A:SER626.N`) | All atoms inside |
| `NLRP3 (9HG4)` | **Baicalein** | 7 | `-5.96` | `42.62 uM` | `21` | `2.71 Å` (`A:THR659.OG1`) | All atoms inside |
| `NLRP3 (9HG4)` | **Melatonin** | 17 | `-5.93` | `44.89 uM` | `3` | `2.87 Å` (`A:ASP662.OD2`) | All atoms inside |
| `NLRP3 (9HG4)` | **Resveratrol** | 2 | `-5.87` | `49.96 uM` | `43` | `2.71 Å` (`A:TYR443.OH`) | All atoms inside |
| `NLRP3 (9HG4)` | **Quercetin** | 17 | `-5.63` | `74.38 uM` | `14` | `2.46 Å` (`A:GLN624.O`) | All atoms inside |
| `IKBKB (4KIK)` | **Curcumin** | 43 | `-7.71` | `2.22 uM` | `14` | `2.59 Å` (`B:ASP166.OD1`) | All atoms inside |
| `IKBKB (4KIK)` | **Resveratrol** | 29 | `-6.78` | `10.77 uM` | `4` | `2.68 Å` (`B:GLU61.OE2`) | All atoms inside |
| `IKBKB (4KIK)` | **Baicalein** | 7 | `-6.67` | `13.00 uM` | `9` | `2.58 Å` (`B:ASP166.OD1`) | All atoms inside |
| `IKBKB (4KIK)` | **Quercetin** | 1 | `-6.50` | `17.29 uM` | `15` | `2.68 Å` (`B:GLU97.O`) | All atoms inside |
| `IKBKB (4KIK)` | **Melatonin** | 22 | `-6.46` | `18.41 uM` | `9` | `2.98 Å` (`B:ASP166.N`) | All atoms inside |
| `IL1B (8C3U)` | **Baicalein** | 8 | `-6.28` | `25.12 uM` | `36` | `2.81 Å` (`A:GLU50.OE2`) | All atoms inside |
| `IL1B (8C3U)` | **Melatonin** | 3 | `-5.87` | `49.38 uM` | `14` | `3.06 Å` (`A:GLU50.OE1/2`) | All atoms inside |
| `IL1B (8C3U)` | **Resveratrol** | 4 | `-5.39` | `111.84 uM` | `41` | `2.75 Å` (`A:LYS97.NZ`) | All atoms inside |
| `IL1B (8C3U)` | **Curcumin** | 42 | `-5.14` | `171.00 uM` | `19` | `2.89 Å` (`A:LYS94.NZ`) | All atoms inside |
| `IL1B (8C3U)` | **Quercetin** | 12 | `-5.12` | `175.84 uM` | `8` | `2.71 Å` (`A:LYS92.O`) | All atoms inside |

---

## 3. Verification of 300 Geometric Interaction Records

Independent 3D recalculation against `datasets/processed/receptors/pdbqt/*.pdbqt` and `*_best_pose.pdbqt` verified **300 / 300** (`100%`) of the rows in `datasets/results/interaction_analysis.csv`:

- **Hydrogen Bond (Receptor Donor):** `53` rows (`D–A ≤ 3.5 Å`, explicit `D–H···A ≥ 120°`) — `53/53` verified.
- **Hydrogen Bond (Ligand Donor):** `38` rows (`D–A ≤ 3.5 Å`, explicit `D–H···A ≥ 120°`) — `38/38` verified.
- **Hydrophobic / Aromatic Contact:** `202` rows (`C/A–C/A ≤ 4.0 Å`, closest pair per residue) — `202/202` verified.
- **Cofactor Contact (NAD):** `5` rows (`SIRT1 NAD602` heavy-atom contact `≤ 4.0 Å`) — `5/5` verified.
- **Metal Contact (Zn):** `2` rows (`MMP13 ZN601` to ligand oxygen `≤ 3.5 Å`) — `2/2` verified.
- **H-bond count parity:** `hydrogen_bond_count` in `molecular_docking_results.csv` matches the exact H-bond row count per combination in `interaction_analysis.csv` for **25 / 25** runs.

---

## 4. Configuration, Centroid, Receptor & Grid Documentation Audit

- **Ligand `about` Centroids:** Every working `.dpf` under `datasets/results/docking_runs/` matches its prepared ligand PDBQT geometric centroid to `≤ 0.0006 Å`:
  - `Baicalein_5281605`: `-0.556, -0.043, 0.001`
  - `Curcumin_969516`: `-0.004, -0.187, 0.078`
  - `Melatonin_896`: `-0.054, -0.186, -0.123`
  - `Quercetin_5280343`: `0.160, 0.020, 0.087`
  - `Resveratrol_445154`: `-0.149, -0.085, 0.019`
- **Receptors, Metals, and Cofactors:**
  - `MMP13 (2OW9)`: `1597` atoms, catalytic `ZN601` (`12.14 Å` from center, inside grid box), structural `ZN602`, and `CA603–605`; `MMP13_2OW9.glg` confirms `Zn` map (`2` Zn atoms) generated cleanly.
  - `SIRT1 (4I5I)`: `2664` atoms, preserved `NAD602` (`5.02 Å` from center, inside active site), structural `ZN603` (`25.03 Å` away, outside pocket).
  - `NLRP3 (9HG4)`: `4836` atoms, preserved `ADP702` (`9.72 Å` from center).
  - `IKBKB (4KIK)`: `6501` atoms (Chain B kinase ATP pocket centered at `-13.758, -32.094, -73.614`).
  - `IL1B (8C3U)`: `1489` atoms (Chain A small-molecule pocket centered at `-18.083, -5.039, -41.894`).

---

## 5. Database & Live Dashboard Verification

- **SQLite (`backend/discdocknet.db`):** `25` rows in `docking_results`, `5` in `compounds`, `14` in `proteins`, `1` in `dataset_uploads`; **0** mismatches against `molecular_docking_results.csv`.
- **Live FastAPI + Vite Stack (`127.0.0.1:8000` & `127.0.0.1:5173`):**
  - `GET /` -> HTTP `200` (`DiscDockNet` SPA served).
  - `GET /api/dashboard` -> HTTP `200`, `docking_records_count: 25`, `docking_status_counts: {'completed': 25, 'failed': 0, 'incomplete': 0}`, `docking_performed: true`.
  - `GET /api/docking` -> HTTP `200`, `total_records: 25`, all `5` target filters (`MMP13`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`) return `5` rows each.
  - `GET /api/search?q=Curcumin` -> HTTP `200`, `5` docking matches.
  - JSX component audit of `DashboardPage.jsx` and `DockingPage.jsx` confirms the status badges, 25-bar energy chart (`completedResults.slice(0, 25)`), computational disclaimer banner, target dropdowns, and full 25-row table bind directly to these verified fields.
  - *Note on Live Browser Visual Inspection:* Automated Chrome DevTools connection (`browser` subagent) could not attach because Chrome remote debugging (`chrome://inspect/#remote-debugging` / `DevToolsActivePort`) was not active in the user's Chrome session; all server routes, Vite proxy, production `vite build`, and React component bindings were verified directly.

---

## 6. Issues, Inconsistencies & Housekeeping Items Requiring Attention

1. **Upstream DPF Templates Still Retain Old `about` Values (High Reproducibility Risk if Re-run Directly):**
   - Because `datasets/processed/` was preserved unmodified, `datasets/processed/docking_configs/dpf/*.dpf` still contain the receptor `gridcenter` on the `about` line instead of each ligand's PDBQT centroid. Only the executed copies in `datasets/results/docking_runs/` carry the corrected ligand `about` values.
   - *Recommendation:* Before archiving or running any new compounds using `datasets/processed/docking_configs/dpf/`, update those upstream DPF templates (or regenerate them with true ligand centroids) and keep `datasets/docking_configuration_manifest.csv` (`execution_status` currently `pending_autodock4_binary`) synchronized with the final execution status.
2. **`random_seeds` Column in `docking_execution_manifest.csv` Reads `"recorded in DLG"`:**
   - The regex used to build `docking_execution_manifest.csv` looked for `"Using random number generator seed"`, whereas AutoDock 4.2.6 prints `"Random number generator was seeded with values <pid>, <time>."` plus per-run `Seed:` lines inside each `.dlg`. The actual seeds exist in all 25 `.dlg` logs, but the manifest CSV column is a placeholder string.
3. **`molecular_docking_results.csv` Summary Truncation vs. `interaction_analysis.csv`:**
   - `molecular_docking_results.csv` lists only the closest `6` (`interaction_details`) or `8` (`interacting_residues`) hydrophobic contacts per run, whereas `interaction_analysis.csv` retains all contacts (**20 / 25** runs have `> 6` hydrophobic contacts, up to `14` on `Curcumin_SIRT1_4I5I`). Downstream analyses should use `interaction_analysis.csv` for full contact lists.
4. **Numeric Atom Names on `SIRT1 NAD602` (`64`, `66`, `70`) & Blank `rmsd` Column:**
   - Meeko assigned integer atom names (`0..71`) to `NAD602` in `SIRT1_4I5I.pdbqt`, appearing as `A:NAD602.70` in `interaction_analysis.csv`.
   - `rmsd` in `molecular_docking_results.csv` is blank (`""`, rendered as `-` in `DockingPage.jsx`) because external nutraceutical cross-docking has no co-crystal pose; `.dlg` `RMSD from reference structure` (`40–78 Å`) only reflects offset from `(0, 0, 0)` PubChem input coordinates.

---

## 7. Scientific Limitations & Suspicious/Notable Pose Caveats

1. **Tight `Zn–O` Distance in `Melatonin_MMP13_2OW9` (`1.75 Å`):**
   - In `MMP13 (2OW9)`, `Melatonin` Run 12 (`-8.45 kcal/mol`) coordinates catalytic `ZN601` at `1.755 Å` (`Resveratrol` Run 31 coordinates it at `1.949 Å`). Canonical tetrahedral/octahedral `Zn–O` coordination distances in metalloprotein crystal structures are typically `1.95–2.20 Å`. The shorter `1.75 Å` contact reflects AutoDock 4.2.6's standard non-bonded `+2.000` electrostatic + Lennard-Jones Zn potential (without specialized `AutoDock4Zn` coordination pseudo-atoms) combined with low cluster convergence (`2/50`). Treat this pose with structural caution.
2. **Low Cluster Convergence in `10 / 25` Runs (`cluster_size < 10 / 50`):**
   - Particularly `Melatonin_MMP13_2OW9` (`2/50`, whereas `C3` has `n=11` at `-7.94`), `Melatonin_NLRP3_9HG4` (`3/50`), `Melatonin_SIRT1_4I5I` (`3/50`), `Resveratrol_IKBKB_4KIK` (`4/50`, whereas `C2` has `n=21` at `-6.50`), `Curcumin_NLRP3_9HG4` (`7/50`), `Curcumin_MMP13_2OW9` (`8/50`), `Resveratrol_MMP13_2OW9` (`8/50`, whereas `C3` has `n=29` at `-7.84`), and `Quercetin_IL1B_8C3U` (`8/50`, whereas `C2` has `n=38` at `-5.02`). Presenting both the lowest-energy pose and the most-populated cluster in the thesis strengthens scientific rigor.
3. **Rigid Receptor, Default Tautomers & Scoring Function Limits:**
   - Receptors were rigid (`ADP`/`NAD`/`Zn`/`Ca` fixed); ligands used neutral PubChem 3D protomers (`Curcumin` in diketo tautomer rather than enol tautomer, which can alter metal chelation geometry on `MMP13`); implicit `dielectric = -0.1465` solvent cannot replace explicit water bridges or MM-GBSA / MD refinement.
4. **Interpretation Boundary:**
   - Scores are computational predictions only, cannot be compared directly as equivalent experimental affinities across different proteins (`MMP13`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`), and do not prove biochemical inhibition or therapeutic efficacy for IVDD without wet-lab validation.
