# DiscDockNet Molecular Docking & Interaction Analysis Report

**Generated At:** 2026-12-03 06:47:48 UTC  
**Docking Engine:** AutoDock 4.2.6 (`autogrid4` & `autodock4`, WSL2 Ubuntu `amd64`)  
**Search Parameters:** Lamarckian Genetic Algorithm (`ga_run = 50`, `ga_pop_size = 150`, `ga_num_evals = 2,500,000`, `ga_num_generations = 27,000`, `rmstol = 2.0 Å`, grid spacing `0.375 Å`, `dielectric = -0.1465`).  
**Primary Targets Included (Positive-Control Redocking RMSD ≤ 2.0 Å):** `MMP13 (2OW9)`, `IL1B (8C3U)`, `IKBKB (4KIK)`, `NLRP3 (9HG4)`, `SIRT1 (4I5I)`.  
**Excluded From Primary Analysis:** `ADAMTS5`, `TNF`, `STAT3`, `MMP7` (did not pass positive-control small-molecule redocking ≤ 2.0 Å).

---

## 1. Execution Status Summary

- **Total Planned Combinations:** 25 (5 validated receptors × 5 nutraceutical compounds)
- **Successful (`completed`):** **25 / 25**
- **Failed (`failed`):** **0 / 25**
- **Incomplete (`incomplete`):** **0 / 25**

> **Configuration Audit Note (`about` Ligand Center Fix):** The upstream DPF templates under `datasets/processed/docking_configs/dpf/` placed the receptor `gridcenter` coordinates into the `about` keyword instead of each ligand's own PDBQT coordinate centroid (which lies near `(0, 0, 0)` for PubChem 3D nutraceutical ligands). On initial execution that placed rotated poses outside the grid box (`extnrg`, `+10^7` kcal/mol). While preserving `datasets/processed/docking_configs/` unmodified, every working DPF under `datasets/results/docking_runs/` was updated to its ligand's true PDBQT center before re-running AutoDock 4.2.6.

---

## 2. Scientific Limitations & Interpretation Rules

- **Computational Predictions Only:** All binding energies (`kcal/mol`) and estimated `Ki` values are computational AutoDock 4.2.6 scoring-function predictions, **not** experimentally measured binding affinities.
- **No Cross-Protein Equivalence:** Do **not** compare docking scores across different target proteins as directly equivalent binding affinities, because pocket volume, solvation, metal ions (`Zn`/`Ca`), and cofactors (`ADP`/`NAD`) differ across receptors.
- **No Therapeutic / Inhibition Proof:** Favorable docking scores do **not** prove biological inhibition, pathway modulation, clinical effectiveness, or therapeutic benefit without experimental biochemical and cellular validation.
- **Tautomer & Protonation Caveat:** Curcumin was docked in its PubChem 3D diketo tautomer (`CID:969516`), and polyphenols (`Quercetin`, `Baicalein`, `Resveratrol`) were docked in standard neutral states.

---

## 3. Per-Target Predicted Docking Results (Grouped Within Each Receptor)

### MMP13 (`PDB: 2OW9`)

| Compound | Best Predicted Energy (kcal/mol) | Est. Ki | Run # (Cluster Size) | Top 3 Clusters | Hydrogen Bonds (≤3.5 Å, ≥120°) | Key Interacting Residues | Status |
|---|---:|---|---:|---|---|---|---|
| **Curcumin** | -10.59 | 17.37 nM | Run 49 (8/50) | C1(n=8): -10.59; C2(n=10): -10.54; C3(n=6): -9.32 | THR224(3.27A); LYS228(2.9A); MET232(2.86A) | A:HIS201, A:ILE222, A:LEU197, A:LEU218, A:LYS228, A:MET232, A:PHE231, A:PRO234, A:THR224, A:TYR223, A:VAL198 | `completed` |
| **Resveratrol** | -8.69 | 425.46 nM | Run 31 (8/50) | C1(n=8): -8.69; C2(n=13): -7.87; C3(n=29): -7.84 | LEU164(2.89A); GLU202(2.84A); THR224(3.39A) | A:GLU202, A:HIS201, A:ILE222, A:LEU164, A:LEU197, A:PRO221, A:THR224, A:TYR223, A:ZN601 | `completed` |
| **Melatonin** | -8.45 | 640.19 nM | Run 12 (2/50) | C1(n=2): -8.45; C2(n=7): -8.13; C3(n=11): -7.94 | GLY162(3.14A); PHE220(2.88A) | A:GLU202, A:GLY162, A:HIS166, A:HIS201, A:HIS205, A:LEU163, A:LEU164, A:PHE220, A:PRO221, A:TYR223, A:ZN601 | `completed` |
| **Baicalein** | -8.14 | 1.09 uM | Run 19 (26/50) | C1(n=26): -8.14; C2(n=24): -7.97 | THR226(3.13A); THR226(3.01A); LYS228(2.76A); MET232(2.78A); MET232(2.5A) | A:LEU197, A:LEU218, A:LYS228, A:MET232, A:PHE220, A:THR224, A:THR226, A:TYR225 | `completed` |
| **Quercetin** | -7.59 | 2.75 uM | Run 27 (40/50) | C1(n=40): -7.59; C2(n=6): -7.01; C3(n=3): -6.92 | THR226(3.49A); LYS228(2.84A); MET232(3.12A); ILE222(2.9A); GLY216(3.08A); MET232(3.08A) | A:GLY216, A:ILE222, A:LEU197, A:LEU218, A:LYS228, A:MET232, A:PRO234, A:THR226 | `completed` |

### IL1B (`PDB: 8C3U`)

| Compound | Best Predicted Energy (kcal/mol) | Est. Ki | Run # (Cluster Size) | Top 3 Clusters | Hydrogen Bonds (≤3.5 Å, ≥120°) | Key Interacting Residues | Status |
|---|---:|---|---:|---|---|---|---|
| **Baicalein** | -6.28 | 25.12 uM | Run 8 (36/50) | C1(n=36): -6.28; C2(n=14): -5.45 | LYS94(2.96A); GLU50(2.81A) | A:ALA59, A:GLU50, A:LYS94, A:MET95, A:PRO57, A:SER45, A:VAL3, A:VAL47 | `completed` |
| **Melatonin** | -5.87 | 49.38 uM | Run 3 (14/50) | C1(n=14): -5.87; C2(n=3): -5.87; C3(n=9): -5.85 | LYS94(3.16A); GLU50(3.06A); GLU50(3.06A) | A:GLU50, A:LYS94, A:MET95, A:PHE46, A:PRO57, A:PRO91, A:SER45, A:VAL3, A:VAL47 | `completed` |
| **Resveratrol** | -5.39 | 111.84 uM | Run 4 (41/50) | C1(n=41): -5.39; C2(n=5): -5.26; C3(n=2): -4.92 | MET95(3.17A); LYS97(2.75A); LYS92(2.84A) | A:LYS92, A:LYS97, A:MET95, A:PRO57, A:VAL100 | `completed` |
| **Curcumin** | -5.14 | 171.00 uM | Run 42 (19/50) | C1(n=19): -5.14; C2(n=1): -4.83; C3(n=6): -4.80 | LYS94(2.89A); MET95(2.9A); LYS97(3.06A) | A:GLU50, A:LYS94, A:LYS97, A:MET95, A:PRO57, A:VAL100, A:VAL47 | `completed` |
| **Quercetin** | -5.12 | 175.84 uM | Run 12 (8/50) | C1(n=8): -5.12; C2(n=38): -5.02; C3(n=3): -4.49 | MET95(2.95A); LYS92(2.71A); GLU50(2.79A) | A:ALA59, A:GLU50, A:LYS92, A:MET95, A:PRO57, A:SER45, A:VAL3, A:VAL47, A:VAL58 | `completed` |

### IKBKB (`PDB: 4KIK`)

| Compound | Best Predicted Energy (kcal/mol) | Est. Ki | Run # (Cluster Size) | Top 3 Clusters | Hydrogen Bonds (≤3.5 Å, ≥120°) | Key Interacting Residues | Status |
|---|---:|---|---:|---|---|---|---|
| **Curcumin** | -7.71 | 2.22 uM | Run 43 (14/50) | C1(n=14): -7.71; C2(n=2): -7.51; C3(n=6): -7.15 | CYS99(2.81A); ASP166(2.98A); ASP166(2.59A) | B:ALA42, B:ASP166, B:CYS99, B:ILE165, B:LEU21, B:LEU94, B:LYS44, B:VAL152, B:VAL29 | `completed` |
| **Resveratrol** | -6.78 | 10.77 uM | Run 29 (4/50) | C1(n=4): -6.78; C2(n=21): -6.50; C3(n=17): -6.29 | CYS99(2.8A); LEU167(2.88A); GLU97(3.02A); GLU61(2.68A) | B:ALA42, B:ASP166, B:CYS99, B:GLU61, B:GLU97, B:ILE165, B:LEU167, B:LEU21, B:LEU94, B:LYS44, B:MET65, B:MET96 | `completed` |
| **Baicalein** | -6.67 | 13.00 uM | Run 7 (9/50) | C1(n=9): -6.67; C2(n=3): -6.61; C3(n=10): -6.58 | ASN28(3.27A); LYS44(3.16A); ASP166(3.19A); ASP166(2.58A) | B:ASN28, B:ASP166, B:CYS99, B:ILE165, B:LEU21, B:LYS44, B:MET96, B:VAL152, B:VAL29 | `completed` |
| **Quercetin** | -6.50 | 17.29 uM | Run 1 (15/50) | C1(n=15): -6.50; C2(n=8): -6.46; C3(n=20): -5.98 | CYS99(2.97A); ASP103(2.79A); CYS99(2.78A); GLU97(2.68A) | B:ALA42, B:ASP103, B:CYS99, B:GLU97, B:GLY102, B:ILE165, B:MET96, B:TYR98, B:VAL152 | `completed` |
| **Melatonin** | -6.46 | 18.41 uM | Run 22 (9/50) | C1(n=9): -6.46; C2(n=9): -6.17; C3(n=16): -6.00 | ASP166(2.98A) | B:ALA42, B:ASP166, B:CYS99, B:ILE165, B:LEU21, B:LYS44, B:MET96, B:VAL29 | `completed` |

### NLRP3 (`PDB: 9HG4`)

| Compound | Best Predicted Energy (kcal/mol) | Est. Ki | Run # (Cluster Size) | Top 3 Clusters | Hydrogen Bonds (≤3.5 Å, ≥120°) | Key Interacting Residues | Status |
|---|---:|---|---:|---|---|---|---|
| **Curcumin** | -8.33 | 787.38 nM | Run 47 (7/50) | C1(n=7): -8.33; C2(n=2): -7.70; C3(n=14): -7.45 | ALA228(2.9A); ARG351(3.11A); TYR565(3.26A); SER626(2.66A); TYR632(3.39A); THR659(2.68A); ASP662(3.11A); GLN624(2.75A) | A:ALA228, A:ARG351, A:ASP662, A:GLN624, A:GLU629, A:ILE411, A:ILE574, A:PHE575, A:PRO625, A:SER626, A:THR659, A:TYR565, A:TYR632, A:VAL353 | `completed` |
| **Baicalein** | -5.96 | 42.62 uM | Run 7 (21/50) | C1(n=21): -5.96; C2(n=11): -5.68; C3(n=18): -5.56 | ARG578(3.31A); ARG578(2.93A); THR659(2.71A); ASP662(3.18A) | A:ALA228, A:ARG578, A:ASP662, A:ILE411, A:MET408, A:PHE410, A:PHE575, A:THR659, A:TYR632, A:VAL414 | `completed` |
| **Melatonin** | -5.93 | 44.89 uM | Run 17 (3/50) | C1(n=3): -5.93; C2(n=11): -5.63; C3(n=2): -5.51 | ALA227(2.94A); ARG578(3.48A); ARG578(2.97A); ASP662(2.87A); GLU369(3.0A) | A:ALA227, A:ARG578, A:ASP662, A:GLN225, A:GLU369, A:GLY226, A:PHE410, A:THR659, A:TYR632 | `completed` |
| **Resveratrol** | -5.87 | 49.96 uM | Run 2 (43/50) | C1(n=43): -5.87; C2(n=6): -5.09; C3(n=1): -4.95 | ARG578(2.88A); THR659(2.98A); ASP662(3.2A); TYR443(2.71A) | A:ARG578, A:ASP662, A:ILE411, A:LEU413, A:MET408, A:PHE410, A:THR439, A:THR659, A:TYR443, A:TYR632, A:VAL414 | `completed` |
| **Quercetin** | -5.63 | 74.38 uM | Run 17 (14/50) | C1(n=14): -5.63; C2(n=3): -5.52; C3(n=2): -5.34 | ALA228(2.62A); ARG351(2.95A); ARG578(3.2A); SER626(2.95A); GLN624(2.46A); GLU629(2.94A) | A:ALA227, A:ALA228, A:ARG351, A:ARG578, A:GLN624, A:GLU629, A:SER626, A:VAL353 | `completed` |

### SIRT1 (`PDB: 4I5I`)

| Compound | Best Predicted Energy (kcal/mol) | Est. Ki | Run # (Cluster Size) | Top 3 Clusters | Hydrogen Bonds (≤3.5 Å, ≥120°) | Key Interacting Residues | Status |
|---|---:|---|---:|---|---|---|---|
| **Curcumin** | -10.18 | 34.44 nM | Run 13 (16/50) | C1(n=16): -10.18; C2(n=3): -8.37; C3(n=3): -8.10 | GLN320(2.79A); VAL412(2.69A) | A:ASP348, A:GLN320, A:HIS363, A:ILE270, A:ILE347, A:NAD602, A:PHE273, A:PHE297, A:PHE413, A:PRO318, A:VAL412 | `completed` |
| **Melatonin** | -7.95 | 1.50 uM | Run 42 (3/50) | C1(n=3): -7.95; C2(n=29): -7.56; C3(n=10): -7.12 | GLY319(3.36A); GLN320(2.7A); ILE347(3.0A); ASP348(2.97A) | A:ASN346, A:ASP348, A:GLN320, A:GLY319, A:ILE270, A:ILE316, A:ILE347, A:LEU350, A:PHE321, A:PRO318 | `completed` |
| **Baicalein** | -7.60 | 2.67 uM | Run 10 (20/50) | C1(n=20): -7.60; C2(n=20): -7.48; C3(n=6): -7.12 | GLN320(2.76A); GLU315(2.87A); TYR317(2.96A) | A:ASN346, A:ASP348, A:GLN320, A:GLU315, A:ILE270, A:ILE316, A:ILE347, A:NAD602, A:PHE273, A:PHE321, A:TYR317 | `completed` |
| **Resveratrol** | -7.34 | 4.19 uM | Run 42 (16/50) | C1(n=16): -7.34; C2(n=33): -7.18; C3(n=1): -6.94 | TYR317(2.79A); GLU315(2.61A); GLN345(2.81A) | A:ASN346, A:ASP348, A:GLN345, A:GLU315, A:ILE270, A:ILE316, A:ILE347, A:NAD602, A:PHE273, A:PHE321, A:TYR317 | `completed` |
| **Quercetin** | -7.23 | 5.00 uM | Run 41 (39/50) | C1(n=39): -7.23; C2(n=8): -6.83; C3(n=3): -6.30 | GLN320(2.81A); ILE347(3.27A); GLU315(2.82A) | A:ASN346, A:ASP348, A:GLN320, A:GLU315, A:ILE270, A:ILE316, A:ILE347, A:NAD602, A:PHE273, A:PHE321 | `completed` |

---

## 4. Interaction Analysis Methodology

All interactions in `interaction_analysis.csv` were computed deterministically from the 3D coordinates of each best-scoring docked pose (`*_best_pose.pdbqt`) and its prepared receptor `.pdbqt`:
- **Hydrogen Bonds:** Donor heavy atom (`N`/`O`) to Acceptor heavy atom (`OA`/`NA`/`SA`) distance `≤ 3.5 Å` AND explicit `D–H···A` angle `≥ 120°`.
- **Metal Contacts:** Receptor `Zn`/`Ca` ions to ligand `OA`/`NA`/`N`/`SA`/`S` atoms within `≤ 3.5 Å`.
- **Cofactor Contacts:** Preserved `ADP` (`NLRP3`) or `NAD` (`SIRT1`) atoms within `≤ 4.0 Å` of ligand heavy atoms.
- **Hydrophobic / Aromatic Contacts:** Ligand carbon (`C`/`A`) to receptor carbon (`C`/`A`) heavy-atom distance `≤ 4.0 Å` (closest contact reported per residue).

---

## 5. Output Files & Logs

- **Results Table:** `datasets/results/molecular_docking_results.csv` (and `datasets/results/docking_results.csv`)
- **Interaction Details:** `datasets/results/interaction_analysis.csv`
- **Execution Manifest (with random seeds & paths):** `datasets/results/docking_execution_manifest.csv`
- **Per-Experiment Run Directories (`.gpf`, `.glg`, `.dpf`, `.dlg`, `*_best_pose.pdbqt`):** `datasets/results/docking_runs/`
