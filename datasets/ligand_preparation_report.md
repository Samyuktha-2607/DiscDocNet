# DiscDockNet Ligand Preparation & Audit Report

**Prepared At:** 2026-12-03 05:01:40 UTC  
**Preparation Software & Settings:** `RDKit 2026.9.3` (identity, valence, connectivity, 3D geometry, stereochemistry, tautomer audit) + `Meeko 0.8.0` (`mk_prepare_ligand`, `--charge_model gasteiger`, default non-polar `H` merging, planar amide rigidification).  
**Original Files Policy:** All five original PubChem SDF files in `datasets/raw/compounds/` were preserved unmodified. **No molecular docking was started.**

---

## 1. Executive Summary

- **Total Compounds Audited:** 5 / 5 (`Curcumin`, `Quercetin`, `Resveratrol`, `Melatonin`, `Baicalein`)
- **Raw SDF Verification:** 5 / 5 readable, exact PubChem CID match, valid 3D coordinates, single connected fragment, `0` duplicate/overlapping atoms, `0` abnormal bond lengths, `0` valence errors.
- **Prepared PDBQT Generation:** **5 / 5 succeeded** (`datasets/processed/ligands/`), each containing valid `ROOT`/`ENDROOT`/`BRANCH`/`TORSDOF` torsion trees, Gasteiger partial charges (net `0.000 ± 0.001` after 3-decimal PDBQT rounding), polar hydrogens (`HD`), and valid AutoDock4 atom types (`0` unexpected types).
- **Unresolved Technical Errors:** **0** (all 5 ligands are technically ready for AutoDock 4.2.6 / AutoDock Vina docking, with protonation/tautomer notes documented below).

---

## 2. Raw SDF Identity, 3D Geometry & Stereochemistry Audit

| Compound | PubChem CID | Raw SDF File (Bytes) | Formula / MW | InChIKey | 3D Z-Span (Å) | Stereochemistry | Frags / Overlaps / Bad Bonds |
|---|---:|---|---|---|---:|---|---|
| **Curcumin** | `969516` | `Curcumin.sdf` (7845) | `C21H20O6` / 368.39 | `VFLDPWHFBUODDF-FCXRPNKRSA-N` | 5.911 | `15-23:STEREOE, 16-24:STEREOE` | 1 / 0 / 0 |
| **Quercetin** | `5280343` | `Quercetin.sdf` (6127) | `C15H10O7` / 302.24 | `REFJWTPEDVJJIY-UHFFFAOYSA-N` | 4.53 | `Achiral` | 1 / 0 / 0 |
| **Resveratrol** | `445154` | `Resveratol.sdf` (5893) | `C14H12O3` / 228.25 | `LUKBXSAWLPMMSZ-OWOJBTEDSA-N` | 2.321 | `5-6:STEREOE` | 1 / 0 / 0 |
| **Melatonin** | `896` | `Melatonin.sdf` (5292) | `C13H16N2O2` / 232.28 | `DRLFMBDRBRZALE-UHFFFAOYSA-N` | 4.095 | `Achiral` | 1 / 0 / 0 |
| **Baicalein** | `5281605` | `Baicalein.sdf` (5924) | `C15H10O5` / 270.24 | `FXNFHKRTJBSTCS-UHFFFAOYSA-N` | 1.994 | `Achiral` | 1 / 0 / 0 |

---

## 3. Prepared PDBQT Specifications (`datasets/processed/ligands/`)

| Compound | Prepared PDBQT (Bytes) | PDBQT Atoms (Polar `HD`) | AutoDock Atom Types | Net Charge | Rotatable `BRANCH`es / `TORSDOF` | Status |
|---|---|---:|---|---:|---:|---|
| **Curcumin** | `Curcumin_969516.pdbqt` (3021) | 29 (2) | `A C HD OA` | 0.0 | 10 / 10 | **READY** |
| **Quercetin** | `Quercetin_5280343.pdbqt` (2679) | 27 (5) | `A HD OA` | -0.001 | 6 / 6 | **READY** |
| **Resveratrol** | `Resveratrol_445154.pdbqt` (2023) | 20 (3) | `A C HD OA` | 0.001 | 5 / 5 | **READY** |
| **Melatonin** | `Melatonin_896.pdbqt` (1900) | 19 (2) | `A C HD N OA` | -0.001 | 4 / 4 | **READY** |
| **Baicalein** | `Baicalein_5281605.pdbqt` (2256) | 23 (3) | `A HD OA` | -0.001 | 4 / 4 | **READY** |

---

## 4. Protonation, Tautomerism & Preparation Warnings

- **Curcumin (`CID:969516`):** Neutral diketo tautomer (formal charge 0; phenolic OH pKa ~8.4–10.5 -> predominantly neutral at pH 7.4). Note: In aqueous solution and some active sites, Curcumin exhibits keto-enol tautomerism (PubChem CACTVS tautomer count: 49; RDKit enumerated: 51); this PDBQT encodes the PubChem 3D diketo conformer with both alkene bonds in E (trans) geometry.
- **Quercetin (`CID:5280343`):** Neutral flavone/flavonol microspecies (formal charge 0; 5 phenolic/enolic OH groups). Note: C7-OH / C4'-OH carry weakly acidic phenolic pKa (~7.1–8.4), so minor mono-anionic speciation can occur near pH 7.4.
- **Resveratrol (`CID:445154`):** Neutral trans-stilbenoid (formal charge 0; phenolic OH pKa ~8.8–9.8 -> neutral at pH 7.4; stilbene C=C verified as E/trans). Raw SDF filename is spelled 'Resveratol.sdf' (preserved unmodified); prepared PDBQT normalized to Resveratrol_445154.pdbqt.
- **Melatonin (`CID:896`):** Neutral non-ionizable indole-acetamide (formal charge 0 at pH 7.4). Meeko rigidifies the planar amide C(=O)-NH bond automatically while retaining alkyl/methoxy rotatable torsions.
- **Baicalein (`CID:5281605`):** Neutral 5,6,7-trihydroxyflavone (formal charge 0; phenolic OH groups mostly neutral at pH 7.4, with weak acidity at C6/C7-OH near pKa ~7.5–8.5).

---

## 5. Unresolved / Advisory Ligand Issues

- **Technical blocking issues:** **None** (0 errors across all 5 SDFs and 5 PDBQTs).
- **Scientific advisory notes (non-blocking, for docking interpretation):**
  1. **Curcumin keto–enol tautomerism:** `Curcumin.sdf` encodes the PubChem 3D **diketo** tautomer (`COc1cc(/C=C/C(=O)CC(=O)/C=C/c2ccc(O)c(OC)c2)ccc1O`). If comparing against literature complexes where Curcumin binds in its planar **enol** form, an enol tautomer can optionally be docked alongside `Curcumin_969516.pdbqt`.
  2. **Polyphenol pKa near pH 7.4 (`Quercetin`, `Baicalein`):** Prepared as neutral microspecies (`charge = 0.000`), which is standard for AutoDock 4.2.6; keep in mind minor phenolic deprotonation can occur in solvent at physiological pH.
  3. **Raw filename spelling (`Resveratol.sdf`):** Preserved unmodified in `datasets/raw/compounds/Resveratol.sdf` per non-modification policy; the prepared ligand is cleanly named `Resveratrol_445154.pdbqt`.

---

## 6. Docking Readiness Verdict

**Yes — all five nutraceutical ligands (`Curcumin_969516.pdbqt`, `Quercetin_5280343.pdbqt`, `Resveratrol_445154.pdbqt`, `Melatonin_896.pdbqt`, and `Baicalein_5281605.pdbqt`) are prepared, validated, and ready for AutoDock 4.2.6 / AutoDock Vina molecular docking** against the 9 approved protein receptors (`ADAMTS5`, `MMP7`, `MMP13`, `TNF`, `IL1B`, `IKBKB`, `NLRP3`, `SIRT1`, `STAT3`).
