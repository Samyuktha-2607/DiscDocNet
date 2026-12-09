import React, { useState } from "react";
import { Search, Upload, Download, ArrowLeft } from "lucide-react";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import SearchPage from "./SearchPage";
import ReportsPage from "./ReportsPage";

const WORKSPACE_TABS = [
  { id: "search", label: "Global Search & Filter", icon: Search },
  { id: "uploads", label: "Dataset Upload Manager", icon: Upload },
  { id: "exports", label: "CSV / PDF Exports & Provenance", icon: Download },
];

export default function DataWorkspacePage({ initialSearch = "", onBackDashboard, onDatasetChanged }) {
  const [subTab, setSubTab] = useState(initialSearch ? "search" : "exports");
  const [refreshTick, setRefreshTick] = useState(0);

  function handleUploadEvent() {
    setRefreshTick((t) => t + 1);
    if (onDatasetChanged) onDatasetChanged();
  }

  return (
    <div>
      <div className="module-breadcrumb-row">
        {onBackDashboard && (
          <button type="button" className="btn btn-outline btn-sm" onClick={onBackDashboard}>
            <ArrowLeft size={14} /> Back to Dashboard
          </button>
        )}
        <span className="badge badge-navy">Data Workspace</span>
      </div>

      <div className="page-header" style={{ marginBottom: 14 }}>
        <h2 className="page-title">Data Workspace — Search, Import, Inspection &amp; Export</h2>
        <p className="page-subtitle">
          Centralized data management hub separated from the guided research views. Search across all modules, import or replace CSV/TSV/JSON datasets, inspect timestamped upload provenance, and export CSV tables or the PDF summary.
        </p>
      </div>

      <div className="toolbar" style={{ marginBottom: 18 }}>
        {WORKSPACE_TABS.map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              type="button"
              className={`btn ${subTab === t.id ? "btn-primary" : "btn-outline"}`}
              onClick={() => setSubTab(t.id)}
            >
              <Icon size={15} /> {t.label}
            </button>
          );
        })}
      </div>

      {subTab === "search" && <SearchPage initialQuery={initialSearch} embedded />}

      {subTab === "uploads" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <DatasetUploadPanel
            datasetType="docking"
            title="1. Molecular Docking Results (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="AutoDock 4.2.6"
            schemaHint="Required: compound_name, target_gene, binding_energy. Optional: pdb_id, docking_software, rmsd, inhibition_constant_ki, hydrogen_bonds, interacting_residues, interaction_details, status."
            hasData
            onUploaded={handleUploadEvent}
          />
          <DatasetUploadPanel
            datasetType="ppi"
            title="2. STRING / Cytoscape PPI Network (CSV / TSV / JSON)"
            acceptedFormats=".csv,.tsv,.txt,.json"
            defaultSource="STRING v12"
            schemaHint="CSV/TSV: protein_a (or #node1/preferredName_A), protein_b (or node2/preferredName_B), optional combined_score, experimental_score, database_score, textmining_score, coexpression_score."
            hasData
            onUploaded={handleUploadEvent}
          />
          <DatasetUploadPanel
            datasetType="hub_genes"
            title="3. cytoHubba Hub Gene Rankings (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="Cytoscape cytoHubba"
            schemaHint="Required: gene_symbol (or name/node), ranking (or rank), centrality_score (or score/mcc). Optional: protein_name, algorithm, degree, betweenness, closeness."
            hasData
            onUploaded={handleUploadEvent}
          />
          <DatasetUploadPanel
            datasetType="go"
            title="4. Gene Ontology (GO) Enrichment Results (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="g:Profiler GOSt"
            schemaHint="Required: category (BP/MF/CC), term_id, term_name, gene_count, p_value. Optional: fdr, gene_ratio, background_ratio, fold_enrichment, genes."
            hasData
            onUploaded={handleUploadEvent}
          />
          <DatasetUploadPanel
            datasetType="kegg"
            title="5. KEGG Pathway Enrichment Results (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="g:Profiler GOSt / KEGG"
            schemaHint="Required: pathway_id, pathway_name, gene_count, p_value. Optional: category, fdr, gene_ratio, background_ratio, fold_enrichment, genes."
            hasData
            onUploaded={handleUploadEvent}
          />
          <DatasetUploadPanel
            datasetType="compound_targets"
            title="6. Compound-Target Associations (Optional CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="ChEMBL / BindingDB / STITCH"
            defaultReplaceMode="replace_uploaded"
            allowScopedReplace
            schemaHint="Required: compound_name, gene_symbol. Optional: interaction_type, confidence_score, evidence_source, activity_type, activity_value, activity_units, assay_id, pmid, source_record_id."
            extraGuide={(
              <div style={{ fontSize: 12.2, color: "var(--text-secondary)", lineHeight: 1.5 }}>
                <div style={{ marginBottom: 6 }}>
                  <strong>Experimental Endpoint Integrity:</strong> <code>IC50</code>, <code>Ki</code>, <code>Kd</code>, and <code>EC50</code> measure distinct biochemical properties and must not be treated as interchangeable. Keep computational <code>confidence_score</code> separate from experimental <code>activity_value</code>, include units (<code>nM</code>, <code>uM</code> / <code>µM</code>) for concentration endpoints, and exclude censored values (e.g., <code>&gt;10000</code>). Missing experimental fields remain <code>NULL</code>.
                </div>
                <pre className="csv-sample-block">
{`compound_name,gene_symbol,interaction_type,confidence_score,evidence_source,activity_type,activity_value,activity_units,assay_id,pmid,source_record_id
Curcumin,MMP13,Inhibitor,,ChEMBL,IC50,1.4,uM,CHEMBL_ASSAY_123,12345678,ACT_9001
Quercetin,IKBKB,Direct binding,,BindingDB,Ki,320,nM,BIND_ASSAY_45,23456789,BDBM_5012
Resveratrol,SIRT1,Predicted interaction,0.88,STITCH,,,,,,`}
                </pre>
              </div>
            )}
            onUploaded={handleUploadEvent}
          />
          <DatasetUploadPanel
            datasetType="gene_disease"
            title="7. Open Targets / DisGeNET Gene-Disease Catalog (Append CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="Open Targets / DisGeNET"
            replaceMode="append"
            canClear={false}
            schemaHint="Required: gene_symbol (or target.approvedSymbol / geneSymbol). Optional: protein_name, ensembl_id, uniprot_id, pdb_id, association_score, evidence_source."
            onUploaded={handleUploadEvent}
          />
        </div>
      )}

      {subTab === "exports" && <ReportsPage key={refreshTick} embedded />}
    </div>
  );
}
