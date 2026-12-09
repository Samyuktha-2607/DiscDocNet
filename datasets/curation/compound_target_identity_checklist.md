# DiscDockNet Stage 3 — Compound & Target Identity Verification Checklist

This checklist governs manual and programmatic curation of compound–target associations for DiscDockNet before preparing an import CSV from [compound_target_import_template.csv](file:///d:/DiscDockNet/datasets/curation/compound_target_import_template.csv).

> [!IMPORTANT]
> **Integrity Rules**
> - Record **only verified database/literature evidence**. Never fabricate associations or experimental values, and never auto-generate all $5 \times 14 = 70$ possible pairs.
> - Keep **experimental assays** (`activity_type`, `activity_value`, `activity_units`) strictly separate from **computational predictions** (`confidence_score`).
> - **Never treat `IC50`, `Ki`, `Kd`, and `EC50` as interchangeable.**

---

## 1. Reference Nutraceutical Compounds (5 Approved Ligands)

Verify every curated compound record against the exact parent molecule in [compounds.csv](file:///d:/DiscDockNet/datasets/processed/compounds.csv):

| Canonical `compound_name` | PubChem CID | Formula | Canonical InChIKey | Verification Notes |
|---|---|---|---|---|
| `Curcumin` | `969516` | `C21H20O6` | `VFLDPWHFBUODDF-FCXRPNKRSA-N` | Verify keto–enol/parent `(1E,6E)-1,7-bis(4-hydroxy-3-methoxyphenyl)hepta-1,6-diene-3,5-dione`; exclude synthetic analogs (e.g., EF24, DMC) and metabolites (curcumin glucuronide/sulfate, tetrahydrocurcumin). |
| `Quercetin` | `5280343` | `C15H10O7` | `REFJWTPEDVJJIY-UHFFFAOYSA-N` | Verify aglycone `3,3',4',5,7-pentahydroxyflavone`; do **not** conflate with glycosides (rutin, isoquercitrin, quercitrin) or hydrate salt records unless stripped strictly to parent molecule semantics. |
| `Resveratrol` | `445154` | `C14H12O3` | `LUKBXSAWLPMMSZ-OWOJBTEDSA-N` | Verify *trans*-resveratrol (`(E)-5-[2-(4-hydroxyphenyl)ethenyl]benzene-1,3-diol`); exclude *cis*-isomer if mismatched, oxyresveratrol, pterostilbene, and piceid/polydatin glycosides. |
| `Melatonin` | `896` | `C13H16N2O2` | `DRLFYHBNDNKZMJ-UHFFFAOYSA-N` | Verify `N-[2-(5-methoxy-1H-indol-3-yl)ethyl]acetamide`; exclude 6-hydroxymelatonin and synthetic receptor agonists (ramelteon, agomelatine). |
| `Baicalein` | `5281605` | `C15H10O5` | `FXNFHKDSAJNACK-UHFFFAOYSA-N` | Verify aglycone `5,6,7-trihydroxyflavone`; do **not** conflate with the glucuronide glycoside **baicalin** (PubChem CID 64982). |

### Compound Verification Checklist
- [ ] **Exact Name Match:** `compound_name` matches one of `Curcumin`, `Quercetin`, `Resveratrol`, `Melatonin`, `Baicalein` (required for `compounds.id` linking).
- [ ] **Identifier Cross-Check:** Source database PubChem CID, ChEMBL Parent Molecule ID, or SMILES/InChIKey connectivity block (first 14 chars) matches the reference table above.
- [ ] **Parent Structure Only:** Exclude conjugates/metabolites/glycosides (e.g., baicalin ≠ baicalein; rutin ≠ quercetin) and structural derivatives.
- [ ] **Mixtures & Formulations:** Exclude multi-ingredient extracts or nanoparticle formulations unless activity of the pure single compound is explicitly quantified.

---

## 2. Reference IVDD Target Proteins (14 Approved Human Targets)

Verify every curated target record against the exact *Homo sapiens* protein in [proteins.csv](file:///d:/DiscDockNet/datasets/processed/proteins.csv):

| Canonical `gene_symbol` | Protein Name | UniProt ID | PDB ID | Target Disambiguation Notes |
|---|---|---|---|---|
| `ADAMTS5` | A disintegrin and metalloproteinase with thrombospondin motifs 5 | `Q9UNA0` | `6YJM` | Synonym `AGG-2`, `ADMP-2`; distinguish from `ADAMTS4`. |
| `MMP7` | Matrilysin (Matrix metalloproteinase-7) | `P09237` | `7WXX` | Distinguish from `MMP1`, `MMP3`, `MMP9`, `MMP13`. |
| `MMP13` | Collagenase 3 (Matrix metalloproteinase-13) | `P45452` | `2OW9` | Synonym `CLG3`; verify human MMP13 vs rodent orthologs. |
| `TNF` | Tumor necrosis factor (TNF-alpha) | `P01375` | `2AZ5` | Verify direct binding/modulation of TNF protein (`TNFA`), not only TNF receptor (`TNFRSF1A`) unless documented carefully. |
| `IL6` | Interleukin-6 | `P05231` | `1ALU` | Distinguish direct IL-6 binding/neutralization from indirect downstream mRNA changes or IL6R assays. |
| `IL1B` | Interleukin-1 beta | `P01584` | `8C3U` | Distinguish mature IL-1β protein binding/secretion inhibition from upstream NLRP3/CASP1 cleavage unless directly assayed. |
| `IKBKB` | Inhibitor of nuclear factor kappa-B kinase subunit beta (IKKβ) | `O14920` | `4KIK` | Synonym `IKK2`, `IKK-beta`; distinguish from `CHUK` (`IKKA`) and `IKBKG` (`NEMO`) in multi-subunit IKK complex assays. |
| `NLRP3` | NACHT, LRR and PYD domains-containing protein 3 | `Q96P20` | `9HG4` | Synonym `NALP3`, `CIAS1`; record whether assay measures direct NLRP3 ATPase/binding vs cellular inflammasome readout. |
| `HIF1A` | Hypoxia-inducible factor 1-alpha | `Q16665` | `4H6J` | Distinguish HIF-1α subunit from ARNT (HIF-1β) and HIF-2α (`EPAS1`). |
| `SIRT1` | NAD-dependent protein deacetylase sirtuin-1 | `Q96EB6` | `4I5I` | Distinguish `SIRT1` from `SIRT2`/`SIRT3`; note assay substrate/allosteric activation (`EC50`/`AC50` vs `Kd`). |
| `SOX9` | Transcription factor SOX-9 | `P48436` | `4EUW` | Distinguish DNA-binding/transcriptional assays vs indirect expression changes. |
| `STAT3` | Signal transducer and activator of transcription 3 | `P40763` | `6NJS` | Distinguish SH2-domain binding (`IC50`/`Ki`/`Kd`) vs JAK phosphorylation assays. |
| `COL2A1` | Collagen alpha-1(II) chain | `P02458` | `5NIR` | Structural ECM protein; clearly distinguish mRNA/expression regulation from direct biochemical binding. |
| `ACAN` | Aggrecan core protein | `P16112` | `9DFF` | Structural proteoglycan; clearly distinguish expression/degradation protection from direct binding. |

### Target Verification Checklist
- [ ] **Exact Gene Symbol:** `gene_symbol` matches one of the 14 canonical symbols above (uppercase).
- [ ] **Organism Check:** Source target organism is **Homo sapiens** (NCBI Taxon `9606`), or if non-human ortholog data is tracked in the worksheet, flag it in `target_organism` and do **not** mix silently with human biochemical assays.
- [ ] **Single-Protein Specificity:** UniProt accession matches the table above; protein-complex assays (e.g., IKKα/β heterodimer, NLRP3 inflammasome) are explicitly noted in `interaction_type` / `curation_notes`.

---

## 3. Experimental Activity, Evidence Distinction & Provenance Checklist

- [ ] **Evidence Category Separation:**
  - **Experimental biochemical/biophysical assays** (ChEMBL, BindingDB, PubChem BioAssay, primary biochemical papers) fill `activity_type`, `activity_value`, `activity_units`, `assay_id`, `pmid`, `source_record_id`, and `evidence_source`, keeping `confidence_score` blank unless the database supplies an independent assay confidence score.
  - **Computational predictions** (STITCH, SwissTargetPrediction, SuperPred, PharmMapper) fill `confidence_score` and `evidence_source`, leaving `activity_type`, `activity_value`, and `activity_units` **blank (`NULL`)**.
  - **Qualitative literature links** (e.g., modulation/expression without dose–response constant) record `interaction_type`, `evidence_source`, and `pmid`, leaving `activity_value` and `activity_units` **blank (`NULL`)**.
- [ ] **Strict Endpoint Separation:** `IC50`, `Ki`, `Kd`, and `EC50` are recorded in their exact original `activity_type` without cross-conversion or pooling.
- [ ] **Concentration Units Check:** `IC50`, `Ki`, `Kd`, `EC50`, `AC50`, `GI50`, `LC50`, `ED50`, and `Km` include valid units (`nM`, `uM` / `µM` / `μM`, `pM`, `mM`, `M`) and strictly positive numeric values.
- [ ] **Censored Values Handling:** Records with qualifiers (`>`, `<`, `>=`, `<=`, `~`) are tracked in `activity_relation` inside [compound_target_curation_worksheet.csv](file:///d:/DiscDockNet/datasets/curation/compound_target_curation_worksheet.csv) and **excluded** from [compound_target_import_template.csv](file:///d:/DiscDockNet/datasets/curation/compound_target_import_template.csv) (never strip `>` or `<`).
- [ ] **Provenance Completeness:** Every experimental row records `evidence_source` plus available `assay_id`, numeric `pmid`, and `source_record_id` (required to keep distinct assays separate during `append`).
- [ ] **Import Pre-Flight Validation:** Run [validate_compound_target_curation.py](file:///d:/DiscDockNet/datasets/curation/validate_compound_target_curation.py) before any upload to detect missing identifiers, duplicates, or unsupported activity values.
