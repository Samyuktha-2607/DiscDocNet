# Stage 3 Batch Literature & Database Review: Quercetin, Resveratrol, Melatonin, and Baicalein Across 14 Human IVDD Targets

## Scope & Safety Verification

- **Compounds Investigated (4):** `Quercetin` (PubChem CID `5280343`, `CHEMBL50`), `Resveratrol` (PubChem CID `445154`, `CHEMBL165` / `CHEMBL87333`), `Melatonin` (PubChem CID `896`, `CHEMBL45`), `Baicalein` (PubChem CID `5281605`, `CHEMBL8260`).
- **Human Targets Investigated (14):** `ADAMTS5` (`Q9UNA0`), `MMP7` (`P09237`), `MMP13` (`P45452`), `TNF` (`P01375`), `IL6` (`P05231`), `IL1B` (`P01584`), `IKBKB` (`O14920`), `NLRP3` (`Q96P20`), `HIF1A` (`Q16665`), `SIRT1` (`Q96EB6`), `SOX9` (`P48436`), `STAT3` (`P40763`), `COL2A1` (`P02458`), `ACAN` (`P16112`).
- **Total Compound–Target Pairs Evaluated:** `56` (`4 × 14`), documented across `58` structured records in `remaining_compounds_literature_review.csv`.
- **Databases Queried:** ChEMBL (REST molecule + activity API, including `CHEMBL1173475`, `CHEMBL45`, `CHEMBL8260`), BindingDB (`getLigandsByUniprot` with 14-char InChIKey connectivity matching across all 14 UniProt accessions -> `0` matched hits), PubChem BioAssay (`assaysummary` CSV), and PubMed (batch + targeted direct-binding E-utilities queries).
- **Isolation Guardrails:** Zero records imported into `discdocknet.db`; `compound_target_curation_worksheet.csv` (2 Curcumin candidate rows) and `compound_target_import_template.csv` (0 data rows) left completely unmodified.

## Overall Evidence Counts (56 Compound–Target Pairs)

| Target Evidence Status | Pair Count (out of 56) | Pairs |
| :--- | :---: | :--- |
| `verified direct activity` | 2 | `Quercetin–MMP13`, `Resveratrol–SIRT1` |
| `functional evidence only` | 24 | Quercetin (`TNF`, `IL6`, `IL1B`, `IKBKB`, `NLRP3`, `HIF1A`, `STAT3`); Resveratrol (`TNF`, `IL6`, `IL1B`, `IKBKB`, `NLRP3`, `HIF1A`, `STAT3`); Melatonin (`TNF`, `IL6`, `IL1B`, `NLRP3`, `SIRT1`); Baicalein (`TNF`, `IL6`, `IL1B`, `IKBKB`, `NLRP3`) |
| `expression evidence only` | 27 | Quercetin (`ADAMTS5`, `MMP7`, `SOX9`, `COL2A1`, `ACAN`); Resveratrol (`ADAMTS5`, `MMP7`, `MMP13`, `SOX9`, `COL2A1`, `ACAN`); Melatonin (`ADAMTS5`, `MMP7`, `MMP13`, `IKBKB`, `HIF1A`, `SOX9`, `STAT3`, `COL2A1`, `ACAN`); Baicalein (`ADAMTS5`, `MMP13`, `HIF1A`, `SIRT1`, `SOX9`, `COL2A1`, `ACAN`) |
| `unresolved` | 2 | `Quercetin–SIRT1`, `Baicalein–STAT3` |
| `no evidence found` | 1 | `Baicalein–MMP7` |

### Per-Compound Breakdown

| Compound | Candidate Direct / Importable | Unresolved | Functional Only | Expression Only | No Evidence Found | Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Quercetin** | 1 | 1 | 7 | 5 | 0 | 14 |
| **Resveratrol** | 1 | 0 | 7 | 6 | 0 | 14 |
| **Melatonin** | 0 | 0 | 5 | 9 | 0 | 14 |
| **Baicalein** | 0 | 1 | 5 | 7 | 1 | 14 |

## Verified Direct Biochemical Records (Candidate Associations for Worksheet Review)

1. **Quercetin – MMP13 (`P45452`):** `verified direct activity`
   - **Assay & Value:** Direct fluorimetric inhibition of human recombinant MMP13 catalytic domain, **`IC50 = 8460.0 nM`** (`8.46 uM`; ChEMBL `CHEMBL2051217`, `activity_id=10950095`, PubChem `AID 670315`) and `>30%` inhibition at `10 uM` (`CHEMBL2051223`, `activity_id=10950177`), `PMID 22658537` (`DOI: 10.1016/j.bmc.2012.04.063`).
   - **Limitation:** Individual quercetin IC50 sits in supporting curated data (not stated in the PubMed abstract text).

2. **Resveratrol – SIRT1 (`Q96EB6`):** `verified direct activity`
   - **Assay & Value:** Direct positive allosteric activation of recombinant human SIRT1 in label-free mass spectrometry (`EC50 = 46200.0 nM` / `46.2 uM`, `201%` activity, `CHEMBL933817`, `PMID 18046409`) and fluorescence assays (`EC50 = 23600.0 nM` WT vs `87200.0 nM` R446A allosteric mutant, `CHEMBL2343194`/`CHEMBL2343191`, `PMID 23316803`; `EC1.5 = 46.0–46.3 uM` across `CHEMBL999423`, `CHEMBL4007782`, `CHEMBL5152591`), plus SIRT1-dependent rescue in degenerative human NP cells (`PMID 25503852`, `27792110`).
   - **Crucial Scientific Caveats:** Allosteric activation is substrate-sequence dependent (`PMID 23663735`), `CHEMBL3859515` (`PMID 27669815`) reported inhibition at `100 uM` with `RHKK(Ac)W-NH2`, and some cellular protection occurs independently of SIRT1 (`PMID 31842467`, `39172877`).

## Unresolved Candidate Direct Claims (Require Full-Text Verification Before Import)

1. **Quercetin – SIRT1 (`Q96EB6`):** ChEMBL `CHEMBL5227979` reports single-point `Activity = 60.0 %` (`40%` inhibition) at `312.5 uM` against `SIRT1 (unknown origin)` linked to a SIRT6 perspective (`PMID 34213345`). While NP-cell IDD studies show EX-527 sensitivity (`PMID 33363176`), direct recombinant human SIRT1 engagement is unverified and confounded by AMPK/mitophagy.
2. **Baicalein – STAT3 (`P40763`):** Chinese-language `PMID 38812197` (English abstract) reports an SPR affinity constant `KD = 19.7 uM` on a STAT3 chip after Angong Niuhuang pill extract pull-down (protein species/domain unspecified in abstract), and `PMID 41344519` reports CETSA engagement; however, `PMID 38684798` shows baicalein directly binds upstream **JAK2** in human CRC cells. Full-text verification against purified human STAT3 is required before promotion.

## Complete 4 × 14 Matrix Classification

| Gene | UniProt | Quercetin | Resveratrol | Melatonin | Baicalein |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **ADAMTS5** | `Q9UNA0` | `expression evidence only` | `expression evidence only` | `expression evidence only` | `expression evidence only` |
| **MMP7** | `P09237` | `expression evidence only` | `expression evidence only` | `expression evidence only` | `no evidence found` |
| **MMP13** | `P45452` | `verified direct activity` | `expression evidence only` | `expression evidence only` | `expression evidence only` |
| **TNF** | `P01375` | `functional evidence only` | `functional evidence only` | `functional evidence only` | `functional evidence only` |
| **IL6** | `P05231` | `functional evidence only` | `functional evidence only` | `functional evidence only` | `functional evidence only` |
| **IL1B** | `P01584` | `functional evidence only` | `functional evidence only` | `functional evidence only` | `functional evidence only` |
| **IKBKB** | `O14920` | `functional evidence only` | `functional evidence only` | `expression evidence only` | `functional evidence only` |
| **NLRP3** | `Q96P20` | `functional evidence only` | `functional evidence only` | `functional evidence only` | `functional evidence only` |
| **HIF1A** | `Q16665` | `functional evidence only` | `functional evidence only` | `expression evidence only` | `expression evidence only` |
| **SIRT1** | `Q96EB6` | `unresolved` | `verified direct activity` | `functional evidence only` | `expression evidence only` |
| **SOX9** | `P48436` | `expression evidence only` | `expression evidence only` | `expression evidence only` | `expression evidence only` |
| **STAT3** | `P40763` | `functional evidence only` | `functional evidence only` | `expression evidence only` | `unresolved` |
| **COL2A1** | `P02458` | `expression evidence only` | `expression evidence only` | `expression evidence only` | `expression evidence only` |
| **ACAN** | `P16112` | `expression evidence only` | `expression evidence only` | `expression evidence only` | `expression evidence only` |

## Critical Disambiguation & Assay-Quality Notes

- **BindingDB Absence:** BindingDB (`getLigandsByUniprot` across all 14 human UniProt accessions) returned **0 matched hits** for Quercetin, Resveratrol, Melatonin, and Baicalein.
- **ChEMBL Absence for Melatonin & Baicalein:** Verified against `CHEMBL45` (`Melatonin`) and `CHEMBL8260` (`Baicalein`) — **0 activity records** exist across all 29 ChEMBL target IDs corresponding to the 14 human targets.
- **PubChem BioAssay Misattribution Guardrails:**
  - `Quercetin`: PubChem `AID 1450466` (`IC50 = 1.4 uM`) targets **ELAVL1/HuR** (`GeneID 1994`) bound to TNFalpha ARE RNA, not TNF protein; `AID 2283056` (`Inactive`) targets **COL3A1** (`GeneID 1281`), not `COL2A1` (`GeneID 1280`).
  - `Resveratrol`: PubChem `AID 2283056` / `2284239` (`Inactive`) target **COL3A1** (`GeneID 1281`), not `COL2A1`.
  - `Melatonin`: `PMID 37062104` SH2-domain STAT3 binding (`IC50 = 12.95 uM`) belongs to synthetic napabucasin-melatonin hybrid **7e**, not parent melatonin.
  - `Quercetin & Resveratrol × HIF1A`: ChEMBL `CHEMBL1614456` / `CHEMBL1613803` qHTS HRE pathway reporters show identical potencies (`10000 nM`, `3162.3 nM`, `12589.3 nM`) as both agonist and antagonist while Tox21 `HRE_BLA` and `LTEA_HIF1A` are Inactive, indicating pathway/reporter artifacts rather than direct HIF1A binding.
