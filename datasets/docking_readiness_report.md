# DiscDockNet Molecular Docking Readiness & Configuration Report

**Audit Timestamp:** 2026-12-03 05:04:59 UTC  
**Selected Docking Engine:** **AutoDock 4.2.6** (`autogrid4` + `autodock4`, Lamarckian Genetic Algorithm)  
**Scope:** 9 Approved Protein Targets × 5 Nutraceutical Ligands = **45 Docking Combinations**  
**Execution Status:** **NOT STARTED** (configuration & readiness audit only; no docking scores fabricated).

---

## 1. Docking Engine Selection & PDBQT Compatibility

- **Engine Chosen:** **AutoDock 4.2.6** (`autogrid4` + `autodock4`).
- **Scientific Justification:**
  1. Consistent with the DiscDockNet specification and backend parser (`AutoDock 4.2.6`).
  2. Four of the 9 approved targets (`ADAMTS5`, `MMP7`, `MMP13`, `SIRT1`) contain essential **`Zn`** and/or **`Ca`** ions (`+2.000` formal charge), which are natively parameterized in AutoDock 4.2.6 (`AD4_parameters.dat`), whereas the standard AutoDock Vina forcefield lacks built-in `Zn`/`Ca` parameters.
- **PDBQT Atom-Type Compatibility Verified:**
  - **Ligand atom types (all 5 compounds):** `A C HD N OA` (all 5 present in every `.gpf` `ligand_types` list; `elecmap` + `dsolvmap` included = 7 grid maps per target, well within AutoGrid4 limits).
  - **Receptor atom types (across 9 targets):** `A C Ca HD N NA OA P S SA Zn` (all standard AutoDock 4.2.6 atom types; `P` covers `ADP`, `NAD`, and `IKBKB` phosphorylated `SEP177`/`SEP181`).
  - **Ligand Size Clearance:** The largest compound, **Curcumin** (`span = 15.33 × 7.26 × 4.98 Å`, diagonal `17.68 Å`), fits comfortably inside every grid box (minimum dimension `22.50 Å`).

---

## 2. Validated Grid-Box Configurations (9 Targets, `spacing = 0.375 Å`)

Every grid center and box dimension was derived strictly from the co-crystallized reference ligand (or Chain B peptide pocket in `7WXX`) and verified to enclose 100% of the reference pocket (`ref_inside_box = True`).

| Target (`PDB`) | Chains | Reference Pocket Source | Grid Center `(x, y, z)` (Å) | Grid `npts` `(x, y, z)` | Box Size (Å) | Preserved Metals / Cofactors & Proximity |
|---|---|---|---|---|---|---|
| **ADAMTS5** (`6YJM`) | `A` | `OU5` (GLPG1972) | `(18.264, -6.409, 0.112)` | `60, 60, 68` | `22.50 × 22.50 × 25.50` | `ZN501` (4.16 Å, inside), `CA504` (9.83 Å, inside), `CA502/503` (outside) |
| **MMP7** (`7WXX`) | `A` | `7WXX` Chain B peptide cleft | `(-34.437, -17.165, -8.272)` | `86, 72, 60` | `32.25 × 27.00 × 22.50` | `ZN304` catalytic (6.01 Å, inside), `ZN303` (8.51 Å, inside), `CA301/302` (inside) |
| **MMP13** (`2OW9`) | `A` | `SP6` (S1' inhibitor) | `(52.703, 9.864, 10.668)` | `62, 60, 60` | `23.25 × 22.50 × 22.50` | `ZN601` catalytic (12.14 Å, inside), `ZN602` & `CA603–605` (outside) |
| **TNF** (`2AZ5`) | `A,B` | `307` dimer inhibitor | `(-19.410, 74.651, 33.850)` | `60, 60, 60` | `22.50 × 22.50 × 22.50` | None (homodimer interface `A+B` preserved) |
| **IL1B** (`8C3U`) | `A` | `T9C` antagonist | `(-18.083, -5.039, -41.894)` | `60, 60, 60` | `22.50 × 22.50 × 22.50` | None |
| **IKBKB** (`4KIK`) | `B` | `KSA` kinase inhibitor | `(-13.758, -32.094, -73.614)` | `60, 60, 60` | `22.50 × 22.50 × 22.50` | None (`SEP177/181` phospho-Ser `P` type enabled) |
| **NLRP3** (`9HG4`) | `A` | `A1IUG` (DFV890) | `(-17.481, -35.312, -5.173)` | `60, 60, 60` | `22.50 × 22.50 × 22.50` | `ADP702` preserved (9.72 Å from center, blocks ATP pocket) |
| **SIRT1** (`4I5I`) | `A` | `4I5` (EX527 analog) | `(42.965, -21.414, 18.533)` | `60, 60, 60` | `22.50 × 22.50 × 22.50` | `NAD602` preserved (5.02 Å from center), `ZN603` (25.03 Å) |
| **STAT3** (`6NJS`) | `A` | `KQV` (SD36 SH2) | `(13.028, 55.637, 0.250)` | `60, 88, 64` | `22.50 × 33.00 × 24.00` | None |

---

## 3. Standardized AutoDock 4.2.6 Search Parameters & Special Settings

- **Consistent LGA Parameters Across All 45 Combinations:** `ga_run 50`, `ga_pop_size 150`, `ga_num_evals 2500000`, `ga_num_generations 27000`, `rmstol 2.0`, `dielectric -0.1465`, `smooth 0.5`.
- **Receptor-Specific Special Settings:**
  - **Metalloproteinases (`ADAMTS5`, `MMP7`, `MMP13`):** Retain catalytic/structural `Zn` and `Ca` (`receptor_types` includes `Ca Zn`). Optionally, if strong zinc-chelation poses occur, `AutoDock4Zn` pseudo-atom calibration can be evaluated as a sensitivity check.
  - **Cofactor-Retaining Targets (`NLRP3`, `SIRT1`):** Retain `ADP702` and `NAD602` (`P` type included in `receptor_types`) so ligands dock strictly into the allosteric/substrate pocket rather than falsely occupying the nucleotide/NAD site.
  - **Phosphorylated Kinase (`IKBKB` `4KIK`):** Chain `B` includes `SEP177`/`SEP181`, requiring `P` and `S` in `receptor_types`.
  - **Dimer Interface (`TNF` `2AZ5`):** Both `A` and `B` chains retained because `307` bridges the dimer cleft.
  - **Extended SH2 Pocket (`STAT3` `6NJS`):** Box height increased to `88` points (`33.00 Å` along Y) to cover the full `KQV` binding region.

---

## 4. Approved Combinations for Docking (45 / 45 Configured)

All **45 combinations** (`Curcumin`, `Quercetin`, `Resveratrol`, `Melatonin`, `Baicalein` × `ADAMTS5`, `MMP7`, `MMP13`, `TNF`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`, `STAT3`) are approved and documented row-by-row in `datasets/docking_configuration_manifest.csv`:
- **AutoGrid4 GPFs (9):** `datasets/processed/docking_configs/gpf/{GENE}_{PDB_ID}.gpf`
- **AutoDock 4.2.6 DPFs (45):** `datasets/processed/docking_configs/dpf/{COMPOUND}_{GENE}_{PDB_ID}.dpf`
- **Box Summaries (9):** `datasets/processed/docking_configs/boxes/{GENE}_{PDB_ID}_gridbox.txt`

*(The remaining 5 prepared targets — `IL6`, `HIF1A`, `SOX9`, `COL2A1`, `ACAN` — are intentionally excluded from this 45-pair batch pending biological/pocket justification.)*

---

## 5. Unresolved Issues & Readiness Verdict

### Unresolved Technical / Scientific Issues
1. **Docking Binaries Not Installed in Current Environment (Execution Blocker):** `autogrid4` and `autodock4` executables are **not installed on `PATH`** in this workspace environment. Configuration files are generated and validated, but actual docking execution requires installing AutoDock 4.2.6 (`autogrid4.exe` & `autodock4.exe`) locally or running these `.gpf`/`.dpf` files on an AutoDock 4.2.6 workstation.
2. **Staged Run Directory Requirement:** AutoDock 4.2.6 `.gpf`/`.dpf` files reference relative filenames (e.g., `ADAMTS5_6YJM.pdbqt`, `Curcumin_969516.pdbqt`). When launching `autogrid4` / `autodock4`, copy or symlink each target's `.pdbqt`, ligand `.pdbqt`, `.gpf`, and `.dpf` into a working run directory per target.
3. **Curcumin Tautomer Advisory:** `Curcumin_969516.pdbqt` represents the PubChem 3D **diketo** tautomer; consider docking the planar keto-enol tautomer as a follow-up sensitivity check if warranted.
4. **Re-docking Control Validation Recommended:** Before interpreting nutraceutical scores, run each co-crystallized reference ligand (`OU5`, `SP6`, `307`, `T9C`, `KSA`, `A1IUG`, `4I5`, `KQV`) back into its prepared receptor to verify `RMSD ≤ 2.0 Å` pose reproduction.

### Is the project ready to begin actual molecular docking?
- **Configuration & Structure Preparation:** **YES — 100% ready** (9 receptor PDBQTs, 5 ligand PDBQTs, 9 validated GPFs, and 45 validated DPFs are complete).
- **Local Execution on This Machine:** **Pending `AutoDock 4.2.6` binary installation** (`autogrid4` / `autodock4`). Once installed (or once copied to a workstation with AutoDock 4.2.6), docking can begin immediately using the validated files in `datasets/processed/docking_configs/`.
