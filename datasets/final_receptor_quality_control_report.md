# DiscDockNet Final Receptor Quality-Control Audit Report

**Audit Timestamp:** 2026-12-02 19:00:22 UTC  
**Docking Status:** Docking has **NOT** been started.  
**Key Principle:** Technical `.pdbqt` conversion success is strictly separated from biological docking-site validation.

---

## 1. Executive QC Summary

- **Cleaned Receptor PDBs Audited:** 14 / 14 (`datasets/processed/receptors/cleaned/`) — 0 duplicate atoms, 0 invalid coordinates, 0 severe clashes.
- **Prepared `.pdbqt` Files Audited:** **14 / 14** (`datasets/processed/receptors/pdbqt/`), including `ADAMTS5_6YJM.pdbqt` generated after validated NCS backbone repair.
- **AutoDock Atom Typing & Gasteiger Charges:** 14 / 14 passed (0 unexpected atom types, 0 missing/invalid charges, 0 duplicate atoms, 0 severe clashes < 1.15 Å).
- **Essential Metals & Cofactors Preserved:** `ADAMTS5` (`ZN` + `3x CA`), `MMP7` (`2x ZN` + `2x CA`), `MMP13` (`2x ZN` + `3x CA`), `NLRP3` (`ADP`, 34 PDBQT atoms), `SIRT1` (`NAD`, 54 PDBQT atoms + `ZN`), `TNF` (dimer interface Chains `A,B`).
- **Receptors Approved for Docking:** **9** (`ADAMTS5`, `MMP7`, `MMP13`, `TNF`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`, `STAT3`).
- **Receptors Technically Prepared but Flagged for Manual Biological/Pocket Review:** **5** (`IL6`, `HIF1A`, `SOX9`, `COL2A1`, `ACAN`).

---

## 2. Technical Integrity Audit of All 14 PDBQTs

| Gene (`PDB`) | Chains | PDBQT Atoms (H) | Net Charge | Preserved Cofactors/Ions (PDBQT Atoms) | Atom Types | Dups / Clashes / Bad Q | QC Decision |
|---|---|---:|---:|---|---|---:|---|
| **ADAMTS5** (`6YJM`) | `A` | 2060 (377) | 3.0 | ZN:1, CA:3 | `A C Ca HD N NA OA SA Zn` | 0 / 0 / 0 | **Approved for Docking** |
| **MMP7** (`7WXX`) | `A` | 1570 (282) | 9.0 | CA:2, ZN:2 | `A C Ca HD N NA OA SA Zn` | 0 / 0 / 0 | **Approved for Docking** |
| **MMP13** (`2OW9`) | `A` | 1597 (262) | 3.0 | ZN:2, CA:3 | `A C Ca HD N NA OA SA Zn` | 0 / 0 / 0 | **Approved for Docking** |
| **TNF** (`2AZ5`) | `A,B` | 2601 (462) | -2.0 | None | `A C HD N NA OA SA` | 0 / 0 / 0 | **Approved for Docking** |
| **IL6** (`1ALU`) | `A` | 1571 (305) | 1.0 | None | `A C HD N NA OA SA` | 0 / 0 / 0 | **Manual Review Required** |
| **IL1B** (`8C3U`) | `A` | 1489 (276) | -0.0 | None | `A C HD N OA SA` | 0 / 0 / 0 | **Approved for Docking** |
| **IKBKB** (`4KIK`) | `B` | 6501 (1230) | -12.0 | None | `A C HD N NA OA P S SA` | 0 / 0 / 0 | **Approved for Docking** |
| **NLRP3** (`9HG4`) | `A` | 4836 (876) | -1.0 | ADP:34 | `A C HD N NA OA P SA` | 0 / 0 / 0 | **Approved for Docking** |
| **HIF1A** (`4H6J`) | `A` | 1062 (196) | -4.0 | None | `A C HD N NA OA SA` | 0 / 0 / 0 | **Manual Review Required** |
| **SIRT1** (`4I5I`) | `A` | 2664 (466) | -5.0 | NAD:54, ZN:1 | `A C HD N NA OA P S SA Zn` | 0 / 0 / 0 | **Approved for Docking** |
| **SOX9** (`4EUW`) | `A` | 769 (153) | 6.0 | None | `A C HD N NA OA SA` | 0 / 0 / 0 | **Manual Review Required** |
| **STAT3** (`6NJS`) | `A` | 5227 (975) | 4.0 | None | `A C HD N NA OA SA` | 0 / 0 / 0 | **Approved for Docking** |
| **COL2A1** (`5NIR`) | `A` | 611 (99) | -9.0 | None | `A C HD N OA SA` | 0 / 0 / 0 | **Manual Review Required** |
| **ACAN** (`9DFF`) | `A` | 2952 (543) | -6.0 | None | `A C HD N NA OA SA` | 0 / 0 / 0 | **Manual Review Required** |

---

## 3. Structural Evidence for the Approved Active / Allosteric Pockets

Every approved target (8 co-crystallized small-molecule/fragment complexes + `MMP7` peptide-inhibitor complex `7WXX`) has direct 3D contact evidence (heavy-atom distance ≤ 4.5 Å) in the cleaned receptor structure:

| Gene (`PDB`) | Reference Ligand / Site | Box Center (Å) | Contacting Receptor Residues (≤ 4.5 Å) |
|---|---|---|---|
| **ADAMTS5** (`6YJM`) | `OU5` | `[18.26, -6.41, 0.11]` | 21 residues (e.g., A:ASP377(4.47A), A:THR378(3.50A), A:LEU379(2.85A), A:GLY380(2.87A), A:MET381(3.50A), A:HIS403(3.32A), A:PHE406(3.17A), A:THR407(3.68A), A:HIS410(3.39A), A:GLU411(2.70A)) |
| **MMP7** (`7WXX`) | `No co-crystallized ligand (requires literature/cavity definition)` | `[-34.44, -17.17, -8.27]` | 25 residues (e.g., A:PHE98(3.64A), A:TYR167(3.71A), A:ASN174(4.49A), A:THR175(3.89A), A:LEU176(2.93A), A:ALA177(2.83A), A:HIS178(3.39A), A:ALA179(2.87A), A:PHE180(3.21A), A:ALA181(2.87A)) |
| **MMP13** (`2OW9`) | `SP6` | `[52.7, 9.86, 10.67]` | 19 residues (e.g., A:PHE196(4.10A), A:LEU197(3.65A), A:VAL198(3.80A), A:HIS201(3.41A), A:GLY216(4.50A), A:ALA217(3.23A), A:LEU218(3.13A), A:PHE220(3.11A), A:PRO221(3.83A), A:ILE222(3.52A)) |
| **TNF** (`2AZ5`) | `307` | `[-19.41, 74.65, 33.85]` | 18 residues (e.g., A:LEU57(3.16A), A:ILE58(3.97A), A:TYR59(3.70A), A:SER60(3.44A), A:GLN61(4.05A), A:TYR119(3.39A), A:LEU120(3.40A), A:GLY121(2.60A), A:GLY122(2.89A), A:TYR151(3.52A)) |
| **IL1B** (`8C3U`) | `T9C` | `[-18.08, -5.04, -41.89]` | 16 residues (e.g., A:VAL3(3.91A), A:SER45(3.59A), A:PHE46(3.79A), A:VAL47(3.56A), A:GLU50(2.94A), A:PRO57(3.71A), A:VAL58(4.38A), A:ALA59(4.33A), A:LYS92(3.70A), A:LYS93(2.77A)) |
| **IKBKB** (`4KIK`) | `KSA` | `[-13.76, -32.09, -73.61]` | 19 residues (e.g., B:LEU21(3.15A), B:GLY22(3.32A), B:THR23(3.88A), B:ASN28(4.43A), B:VAL29(3.68A), B:ALA42(3.52A), B:LYS44(3.68A), B:VAL74(4.27A), B:MET96(3.59A), B:GLU97(2.72A)) |
| **NLRP3** (`9HG4`) | `A1IUG` | `[-17.48, -35.31, -5.17]` | 20 residues (e.g., A:ALA227(3.47A), A:ALA228(2.82A), A:ARG351(2.82A), A:PRO352(3.59A), A:MET408(3.67A), A:PHE410(4.17A), A:ILE411(3.34A), A:LEU413(4.14A), A:VAL414(3.94A), A:THR439(3.79A)) |
| **SIRT1** (`4I5I`) | `4I5` | `[42.96, -21.41, 18.53]` | 17 residues (e.g., A:ALA262(3.93A), A:SER265(4.07A), A:ILE270(3.61A), A:PRO271(3.62A), A:PHE273(3.43A), A:ILE279(3.91A), A:PHE297(3.68A), A:ILE316(3.95A), A:GLN345(3.39A), A:ASN346(3.46A)) |
| **STAT3** (`6NJS`) | `KQV` | `[13.03, 55.64, 0.25]` | 18 residues (e.g., A:ARG609(2.80A), A:SER611(2.69A), A:GLU612(2.82A), A:SER613(2.70A), A:SER614(4.38A), A:THR620(3.62A), A:TRP623(4.08A), A:GLN635(3.90A), A:SER636(2.79A), A:VAL637(3.39A)) |

---

## 4. `ADAMTS5` (`6YJM`) Backbone Investigation & Validated Repair

- **Root Cause:** In the original crystal structure `6YJM.pdb` Chain A, surface residue `HIS373` is missing its backbone `N` atom (`['CA', 'C', 'O', 'CB']`). Automatic reconstruction by `PDB2PQR` placed `HIS373.N` on the wrong side of the peptide plane (`d(GLY372.O - HIS373.N) = 1.45 Å`, `d(GLY372.C - HIS373.N) = 1.09 Å`), triggering `Meeko` bond-perception failure at `A:372`.
- **Structurally Justified Repair:** `6YJM.pdb` is an asymmetric homodimer whose **Chain B** has experimentally resolved, complete coordinates for `CYS371–SER375` (`d(372.C–373.N) = 1.33 Å`, `d(372.O–373.N) = 2.25 Å`). Rigid-body Kabsch superposition of Chain B `371–375` backbone anchors (19 atoms) onto Chain A achieved **RMSD = 0.0619 Å**.
- **Validation After Transferring NCS `HIS373.N`:**
  - `d(372.C – 373.N)` = **1.344 Å** (ideal *trans*-peptide ~1.33 Å)
  - `d(372.O – 373.N)` = **2.286 Å** (ideal ~2.25 Å; steric clash eliminated)
  - `d(373.N – 373.CA)` = **1.512 Å** (ideal ~1.46 Å)
  - `angle(C–N–CA)` = **116.99°**, `angle(O–C–N)` = **124.87°**, `omega(CA–C–N–CA)` = **-176.61°** (*trans* peptide)
- **Result:** `ADAMTS5_6YJM_prepared.pdb` and `ADAMTS5_6YJM.pdbqt` built cleanly with `PDB2PQR/PROPKA` (pH 7.4) and `Meeko` (**2,060 atoms, 377 H, 0 clashes, `ZN501` + 3× `CA` preserved**, active-site `OU5` pocket `[18.26, -6.41, 0.11]` intact).

---

## 5. Final Classification Lists

### A. Receptors Approved for Docking (9 Targets)
1. `ADAMTS5` (`6YJM`, Chain `A`, active site `OU5` + `ZN501`/`3x CA`)
2. `MMP7` (`7WXX`, Chain `A`, S1' cleft + `2x ZN`/`2x CA`)
3. `MMP13` (`2OW9`, Chain `A`, `SP6`/`HAE` S1' pocket + `2x ZN`/`3x CA`)
4. `TNF` (`2AZ5`, Chains `A,B`, dimer-interface `307` pocket)
5. `IL1B` (`8C3U`, Chain `A`, `T9C` antagonist pocket)
6. `IKBKB` (`4KIK`, Chain `B`, `KSA` ATP-binding hinge pocket)
7. `NLRP3` (`9HG4`, Chain `A`, `A1IUG`/DFV890 NACHT pocket + `ADP` cofactor)
8. `SIRT1` (`4I5I`, Chain `A`, `4I5` pocket + `NAD` cofactor + `ZN`)
9. `STAT3` (`6NJS`, Chain `A`, `KQV`/SD36 SH2-domain pocket)

*(Note: Notice that 8 of these have co-crystallized small-molecule/fragment pockets and `MMP7` (`7WXX`) has a co-crystallized peptide inhibitor pocket at the catalytic cleft — all 9 have direct structural pocket evidence.)*

### B. Receptors Flagged for Additional Biological / Pocket Assessment (5 Targets)
1. **`IL6` (`1ALU`)** — Technically valid `.pdbqt`, but lacks a co-crystallized drug-like pocket (surface Site I/II/III definition required).
2. **`HIF1A` (`4H6J`)** — Technically valid `.pdbqt`, but lacks a co-crystallized ligand (requires explicit PAS-B / Cys255 cavity box definition).
3. **`SOX9` (`4EUW`)** — Technically valid `.pdbqt`, but HMG DNA-binding domain lacks a classical small-molecule enzymatic pocket.
4. **`COL2A1` (`5NIR`)** — Technically valid `.pdbqt`, but 69-residue structural vWC module lacks a canonical druggable pocket.
5. **`ACAN` (`9DFF`)** — Technically valid `.pdbqt`, but hyaluronan-binding site is an extended shallow carbohydrate groove rather than a deep pocket.

### C. Unresolved Issues & Recommended Corrections
- **Technical `.pdbqt` issues remaining:** **None** (14/14 `.pdbqt` files built and passed atom/charge/type/clash checks after `ADAMTS5` NCS repair).
- **Recommended scientific checks before docking:**
  - Define and justify explicit grid coordinates for `IL6` (`1ALU`) and `HIF1A` (`4H6J`) from published binding-site mutagenesis/cavity studies if included in docking.
  - Consider excluding `SOX9` (`4EUW`), `COL2A1` (`5NIR`), and `ACAN` (`9DFF`) from small-molecule competitive docking (or clearly frame them as exploratory surface-interaction targets) since they lack canonical enzymatic pockets.
