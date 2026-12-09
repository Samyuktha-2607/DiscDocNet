# DiscDockNet Protein Structure Preparation & Validation Report

**Prepared At:** 2026-12-02 18:55:29 UTC  
**Preparation Workflow:** `Gemmi` chain/cofactor/altloc curation → `PDB2PQR 3.8.0` + `PROPKA 3.5.1` (pH 7.4 side-chain heavy-atom repair & protonation) → `Meeko 0.8.0` / `RDKit 2026.9.3` (Gasteiger charges, AutoDock atom typing, `.pdbqt` export).  
**Original Files Policy:** All original structures in `datasets/raw/protein_structures/` were preserved untouched.

---

## 1. Preparation Summary

- **Total Curated Targets Processed:** 14
- **Cleaned Receptor PDBs Created:** 14 (`datasets/processed/receptors/cleaned/`)
- **PDBQT Files Generated & Validated:** **13 / 14** (`datasets/processed/receptors/pdbqt/`)
- **Unresolved PDBQT Conversions (Flagged for Manual Inspection):** **1** (`ADAMTS5 / 6YJM`)
- **Docking Status:** Docking has **NOT** been started; awaiting manual review of flagged structures and grid-box confirmation.

---

## 2. Per-Target Receptor Preparation Table

| Gene | PDB (Res. Å) | Selected Chain(s) | Missing Res. | AltLocs Resolved | Repaired Sidechains | Preserved Cofactors / Ions | PDBQT Status | PDBQT Atoms (H) | Pocket Assessment |
|---|---|---|---:|---:|---:|---|---|---:|---|
| **ADAMTS5** (`Q9UNA0`) | `6YJM` (2.25) | `A` | 17 | 0 | 5 | Catalytic ZN (1x), structural CA (3x) | **UNRESOLVED** | 0 (0) | Plausible active-site pocket |
| **MMP7** (`P09237`) | `7WXX` (1.5) | `A` | 11 | 5 | 0 | Catalytic/structural ZN (2x), structural CA (2x) | **READY** | 1570 (282) | Plausible active-site pocket |
| **MMP13** (`P45452`) | `2OW9` (1.74) | `A` | 7 | 14 | 0 | Catalytic/structural ZN (2x), structural CA (3x) | **READY** | 1597 (262) | Plausible active-site pocket |
| **TNF** (`P01375`) | `2AZ5` (2.1) | `A,B` | 50 | 0 | 9 | None (dimer interface A+B preserved for 307 pocket) | **READY** | 2601 (462) | Plausible dimer-interface pocket |
| **IL6** (`P05231`) | `1ALU` (1.9) | `A` | 29 | 3 | 5 | None | **READY (Review Pocket)** | 1571 (305) | No co-crystallized ligand pocket (surface-targeted) |
| **IL1B** (`P01584`) | `8C3U` (1.945) | `A` | 2 | 0 | 0 | None | **READY** | 1489 (276) | Plausible allosteric/antagonist pocket |
| **IKBKB** (`O14920`) | `4KIK` (2.83) | `B` | 85 | 1 | 0 | None | **READY** | 6501 (1230) | Plausible ATP-binding kinase pocket |
| **NLRP3** (`Q96P20`) | `9HG4` (2.771) | `A` | 74 | 0 | 18 | ADP nucleotide cofactor (Walker A/B site) | **READY** | 4836 (876) | Plausible NACHT allosteric pocket |
| **HIF1A** (`Q16665`) | `4H6J` (1.52) | `A` | 12 | 0 | 2 | None | **READY (Review Pocket)** | 1062 (196) | Plausible PAS-B internal cavity |
| **SIRT1** (`Q96EB6`) | `4I5I` (2.5) | `A` | 30 | 0 | 9 | NAD cofactor, structural ZN ion | **READY** | 2664 (466) | Plausible catalytic/allosteric pocket |
| **SOX9** (`P48436`) | `4EUW` (2.77) | `A` | 34 | 0 | 7 | None | **READY (Review Pocket)** | 769 (153) | Uncertain / Non-canonical DNA-binding surface |
| **STAT3** (`P40763`) | `6NJS` (2.7) | `A` | 39 | 1 | 24 | None | **READY** | 5227 (975) | Plausible SH2-domain pocket |
| **COL2A1** (`P02458`) | `5NIR` (1.74) | `A` | 13 | 4 | 3 | None | **READY (Review Pocket)** | 611 (99) | No canonical small-molecule pocket (structural module) |
| **ACAN** (`P16112`) | `9DFF` (2.59) | `A` | 63 | 5 | 0 | None | **READY (Review Pocket)** | 2952 (543) | Carbohydrate-binding groove (non-enzymatic) |

---

## 3. Chain Selection, Cofactor Retention & Removal Audit

| Gene | PDB | Removed Unwanted Items | Preserved Biological Elements |
|---|---|---|---|
| ADAMTS5 | `6YJM` | Chain B, OU5 (GLPG1972 inhibitor), 50 HOH | Catalytic ZN (1x), structural CA (3x) |
| MMP7 | `7WXX` | Chain B (7-aa synthetic peptide inhibitor), 148 HOH | Catalytic/structural ZN (2x), structural CA (2x) |
| MMP13 | `2OW9` | Chain B, SP6 inhibitor, HAE hydroxamate fragment, SO4, HOH | Catalytic/structural ZN (2x), structural CA (3x) |
| TNF | `2AZ5` | Chains C, D, inhibitor 307, HOH | None (dimer interface A+B preserved for 307 pocket) |
| IL6 | `1ALU` | 4x SO4, TLA (tartaric acid additive), 120 HOH | None |
| IL1B | `8C3U` | Chain B, T9C antagonist, HOH | None |
| IKBKB | `4KIK` | Chain A (less complete), KSA kinase inhibitor, HOH | None |
| NLRP3 | `9HG4` | A1IUG (DFV890 inhibitor), 76 HOH | ADP nucleotide cofactor (Walker A/B site) |
| HIF1A | `4H6J` | Chain B (ARNT partner), HOH | None |
| SIRT1 | `4I5I` | Chain B, 4I5 (EX527 analog inhibitor), HOH | NAD cofactor, structural ZN ion |
| SOX9 | `4EUW` | DNA Chains B and C, HOH | None |
| STAT3 | `6NJS` | KQV (SD36 inhibitor), 340 HOH | None |
| COL2A1 | `5NIR` | Chain B, EDO, PEG, PG4, P33 (cryoprotectants/PEGs), HOH | None |
| ACAN | `9DFF` | Chain B, Hyaluronan oligosaccharide Chains C and D, surface NAG glycans, HOH | None |

---

## 4. Binding Pocket Assessment & Docking Region Rationale

| Gene | Reference Ligand / Box Center (Å) & Suggested Span (Å) | Rationale & Structural Caveats |
|---|---|---|
| **ADAMTS5** (`6YJM`) | OU5: center=[18.26, -6.41, 0.11] size=[20.0, 20.0, 25.0] | Co-crystallized inhibitor OU5 (GLPG1972) at [18.26, -6.41, 0.11] adjacent to catalytic ZN501 (HIS410/414/420 triad). Manual inspection required before PDBQT: crystal structure 6YJM lacks backbone N on HIS373 causing a 1.45 A GLY372.O-HIS373.N contact after PDB2PQR rebuild. |
| **MMP7** (`7WXX`) | No co-crystallized ligand (requires literature/cavity definition) | Co-crystallized peptide inhibitor (Chain B) occupied the S1' catalytic cleft adjacent to catalytic ZN303; Chain B removed to expose active-site cleft. |
| **MMP13** (`2OW9`) | SP6: center=[52.7, 9.86, 10.67] size=[22.7, 20.0, 22.5]; HAE: center=[62.52, 6.89, 20.39] size=[20.0, 20.0, 20.0] | Co-crystallized selective inhibitor SP6 ([52.70, 9.86, 10.67]) and hydroxamate fragment HAE ([62.52, 6.89, 20.39]) define the S1' pocket and catalytic ZN601 coordination zone. |
| **TNF** (`2AZ5`) | 307: center=[-19.41, 74.65, 33.85] size=[21.1, 20.2, 20.5] | Small-molecule inhibitor 307 ([-19.41, 74.65, 33.85]) binds in the hydrophobic cavity between Chains A and B; both A and B preserved. |
| **IL6** (`1ALU`) | No co-crystallized ligand (requires literature/cavity definition) | Monomeric 1ALU contains only crystallographic SO4/TLA additives (no drug-like ligand). Any docking box must target literature receptor-binding epitopes (Site I/II/III) or blind/cavity search. |
| **IL1B** (`8C3U`) | T9C: center=[-18.08, -5.04, -41.89] size=[21.7, 21.6, 21.0] | Co-crystallized small-molecule antagonist T9C ([-18.08, -5.04, -41.89]) defines a validated binding cavity on Chain A. |
| **IKBKB** (`4KIK`) | KSA: center=[-13.76, -32.09, -73.61] size=[22.3, 20.1, 20.0] | Co-crystallized staurosporine analog KSA ([-13.76, -32.09, -73.61]) defines the ATP-competitive kinase hinge pocket on Chain B (selected over Chain A due to higher completeness). |
| **NLRP3** (`9HG4`) | A1IUG: center=[-17.48, -35.31, -5.17] size=[20.0, 22.3, 20.0] | Co-crystallized inhibitor A1IUG / DFV890 ([-17.48, -35.31, -5.17]) defines the NACHT domain pocket with biological cofactor ADP preserved at the adjacent Walker A/B site. |
| **HIF1A** (`4H6J`) | No co-crystallized ligand (requires literature/cavity definition) | Human HIF-1alpha PAS-B domain (4H6J Chain A, 1.52 A) contains the internal PAS-B cavity / Cys255 site reported for small-molecule HIF-1 inhibitors (no co-crystallized ligand in 4H6J; cavity detection/literature box required). |
| **SIRT1** (`4I5I`) | 4I5: center=[42.96, -21.41, 18.53] size=[20.0, 21.1, 20.0] | Co-crystallized EX527 analog 4I5 ([42.96, -21.41, 18.53]) adjacent to preserved cofactor NAD defines the deacetylase pocket. |
| **SOX9** (`4EUW`) | No co-crystallized ligand (requires literature/cavity definition) | Sole experimental human SOX9 PDB (4EUW, HMG domain) lacks a classical enzymatic pocket; DNA Chains B/C stripped to expose the HMG DNA-binding groove (manual docking-box justification required). |
| **STAT3** (`6NJS`) | KQV: center=[13.03, 55.64, 0.25] size=[22.0, 32.7, 24.0] | Co-crystallized SH2-domain ligand KQV / SD36 ([13.03, 55.64, 0.25]) defines the phosphotyrosine-peptide SH2 binding pocket. |
| **COL2A1** (`5NIR`) | No co-crystallized ligand (requires literature/cavity definition) | 5NIR Chain A is a 69-residue cysteine-rich vWC structural domain with only PEG/EDO cryoprotectants; suitability for small-molecule docking is limited and requires cautious interpretation. |
| **ACAN** (`9DFF`) | Hyaluronan (Chain C): center=[36.12, -13.06, 12.79] size=[38.7, 26.9, 43.1] | Aggrecan G1 domain binds hyaluronan oligosaccharide Chain C ([36.12, -13.06, 12.79]) along an extended shallow surface groove rather than a deep catalytic pocket. |

---

## 5. Unresolved Issues & Targets Requiring Manual Inspection

1. **`ADAMTS5` (`6YJM.pdb`) — Unresolved PDBQT Generation (Manual Repair Required):**
   - **Cause:** In the original crystal structure `6YJM.pdb`, surface residue `HIS373` is missing its backbone `N` atom (`['CA','C','O','CB']`). Rebuilding `HIS373.N` with `PDB2PQR` places `HIS373.N` **1.45 Å** from `GLY372.O`, causing `Meeko` bond perception to detect a spurious inter-residue bond at `A:372` (`bond_excess={1}`).
   - **Why not auto-deleted:** Automatically passing `-x`/`--delete_bad_res` would delete `GLY372` from the protein chain. Because `ADAMTS5` is a key aggrecanase target, manual backbone loop repair (e.g., Modeller / ChimeraX / Swiss-PdbViewer) on residues `372–373` is recommended before `.pdbqt` export. Note that catalytic `ZN501` (`HIS410`/`HIS414`/`HIS420`) and the `OU5` pocket (`[18.26, -6.41, 0.11]`) are intact in `ADAMTS5_6YJM_clean.pdb`.
2. **`SOX9` (`4EUW.pdb`) — Non-Enzymatic DNA-Binding Groove:**
   - `4EUW.pdbqt` was generated cleanly after stripping DNA Chains B/C, but SOX9 HMG is a transcription factor DNA-binding domain without a classical small-molecule pocket.
3. **`COL2A1` (`5NIR.pdb`) — Structural vWC Domain:**
   - `5NIR.pdbqt` was generated cleanly (1.74 Å, verified `P02458`), but as a 69-residue cysteine-rich structural module without a co-crystallized drug-like ligand, docking results must be treated cautiously.
4. **`IL6` (`1ALU.pdb`) & `HIF1A` (`4H6J.pdb`) — No Co-Crystallized Drug Ligand:**
   - Both `.pdbqt` files are complete and verified, but neither crystal structure contains a co-crystallized small-molecule inhibitor; grid boxes must be defined from receptor-interface literature (`1ALU` Site I/II/III) or PAS-B cavity coordinates (`4H6J` Cys255 cavity).
5. **`ACAN` (`9DFF.pdb`) — Shallow Carbohydrate Groove:**
   - `9DFF.pdbqt` is prepared; the reference site (`[36.12, -13.06, 12.79]`) is an extended hyaluronan-binding surface groove rather than a deep catalytic pocket.

---

## 6. Generated Output Locations

- **Original structures (untouched):** `datasets/raw/protein_structures/`
- **Cleaned receptor PDBs:** `datasets/processed/receptors/cleaned/`
- **Extracted reference ligands:** `datasets/processed/receptors/reference_ligands/`
- **Repaired protonated PDBs:** `datasets/processed/receptors/prepared_pdb/`
- **Prepared AutoDock PDBQTs:** `datasets/processed/receptors/pdbqt/` (13 files verified)
- **Receptor manifest:** `datasets/receptor_manifest.csv`
