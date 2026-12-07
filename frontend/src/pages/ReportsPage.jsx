import React, { useEffect, useState } from "react";
import { Download, FileSpreadsheet, FileText, Database } from "lucide-react";
import { fetchDatasetUploads, getCsvExportUrl, getPdfExportUrl } from "../services/api";

const EXPORT_SECTIONS = [
  { key: "compounds", label: "Compound Information", desc: "Five reference nutraceuticals, CIDs, formulas, SMILES, and Lipinski descriptors." },
  { key: "proteins", label: "Protein Information", desc: "IVDD-associated target protein catalog with gene symbols, UniProt IDs, PDB IDs, and imported scores." },
  { key: "compound_targets", label: "Compound-Target Associations", desc: "Imported compound-target links with confidence scores, experimental activity (IC50/Ki/Kd/EC50), assay IDs, PMIDs, and source record IDs." },
  { key: "docking", label: "Molecular Docking Results", desc: "Imported AutoDock 4.2.6 binding energies, RMSDs, Ki values, and H-bond residues." },
  { key: "hub_genes", label: "Hub Gene Results", desc: "Imported Cytoscape / cytoHubba hub gene rankings and centrality scores." },
  { key: "go", label: "Gene Ontology (GO) Analysis", desc: "Imported Biological Process, Molecular Function, and Cellular Component terms." },
  { key: "kegg", label: "KEGG Pathway Analysis", desc: "Imported KEGG pathway enrichment statistics and gene lists." },
];

export default function ReportsPage({ embedded = false }) {
  const [uploads, setUploads] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDatasetUploads()
      .then(setUploads)
      .catch((err) => setError(err.message));
  }, []);

  return (
    <div>
      {!embedded && (
        <div className="page-header">
          <h2 className="page-title">Research Reports &amp; Dataset Provenance</h2>
          <p className="page-subtitle">
            Export structured CSV datasets for each module or generate a compiled PDF research summary reflecting verified database contents.
          </p>
        </div>
      )}

      {error && <div className="notice notice-error">{error}</div>}

      <div className="card" style={{ marginBottom: 18, borderLeft: "4px solid var(--teal-600)" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 16, flexWrap: "wrap" }}>
          <div>
            <h3 className="card-title" style={{ marginBottom: 4 }}>
              <FileText size={18} /> Downloadable PDF Research Summary
            </h3>
            <p style={{ margin: 0, fontSize: 13.5, color: "var(--text-secondary)" }}>
              Compiles project overview, reference compounds, IVDD proteins, and all currently imported docking, hub gene, and enrichment tables (marking unimported modules as pending).
            </p>
          </div>
          <a href={getPdfExportUrl()} className="btn btn-teal" download>
            <Download size={15} /> Download PDF Summary
          </a>
        </div>
      </div>

      <div className="grid-3" style={{ marginBottom: 20 }}>
        {EXPORT_SECTIONS.map((sec) => (
          <div key={sec.key} className="card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
            <div>
              <h3 className="card-title"><FileSpreadsheet size={16} /> {sec.label}</h3>
              <p style={{ fontSize: 13, color: "var(--text-secondary)", marginTop: 0 }}>{sec.desc}</p>
            </div>
            <div>
              <a href={getCsvExportUrl(sec.key)} className="btn btn-primary" download>
                <Download size={14} /> Export CSV
              </a>
            </div>
          </div>
        ))}
      </div>

      <div className="card">
        <h3 className="card-title"><Database size={16} /> Preserved Dataset Upload Audit Log</h3>
        {uploads.length === 0 ? (
          <p style={{ margin: 0, fontSize: 13.5, color: "var(--text-secondary)" }}>
            No dataset files have been uploaded yet. Every uploaded CSV, TSV, or JSON file is preserved on disk and logged here with source and timestamp.
          </p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Dataset Type</th>
                  <th>Original Filename</th>
                  <th>Format</th>
                  <th>Source</th>
                  <th>Rows</th>
                  <th>Mode</th>
                  <th>Uploaded At (UTC)</th>
                </tr>
              </thead>
              <tbody>
                {uploads.map((u) => (
                  <tr key={u.id}>
                    <td className="mono">#{u.id}</td>
                    <td><span className="badge badge-navy">{u.dataset_type}</span></td>
                    <td className="mono">{u.original_filename}</td>
                    <td className="mono">{u.file_format.toUpperCase()}</td>
                    <td>{u.source}</td>
                    <td>{u.row_count}</td>
                    <td>{u.replace_mode}</td>
                    <td className="mono">{new Date(u.uploaded_at).toISOString().replace("T", " ").slice(0, 19)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
