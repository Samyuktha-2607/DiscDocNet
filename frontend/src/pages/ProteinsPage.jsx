import React, { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { fetchProteins } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";
import { IntegrityNotice } from "../components/StatusNotices";

export default function ProteinsPage({ onBackDashboard, onOpenWorkspace }) {
  const [proteins, setProteins] = useState([]);
  const [allCategories, setAllCategories] = useState([]);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("");
  const [error, setError] = useState("");

  async function load(q = query, cat = category) {
    try {
      const data = await fetchProteins(q, cat);
      setProteins(data);
      if (!q && !cat) {
        setAllCategories(Array.from(new Set(data.map((p) => p.functional_category).filter(Boolean))));
      }
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load("", "");
  }, []);

  const categories = allCategories.length > 0
    ? allCategories
    : Array.from(new Set(proteins.map((p) => p.functional_category).filter(Boolean)));

  return (
    <div>
      <ModuleHeader
        badge="14 Human Targets"
        title="IVDD-Associated Protein Targets"
        subtitle="Curated human IVDD protein catalog spanning extracellular matrix proteases, inflammatory cytokines, NF-κB/inflammasome mediators, and structural disc matrix genes."
        guideText="Review UniProt accessions, RCSB PDB crystal/cryo-EM structures, and functional categories for the 14 human targets carried into PPI network analysis and molecular docking."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <IntegrityNotice message="Association with IVDD in literature or Open Targets / DisGeNET does not by itself establish a protein as a validated therapeutic target without experimental validation." />

      <details className="upload-drawer">
        <summary>Dataset Import / Management (Open Targets / DisGeNET Gene-Disease Catalog)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="gene_disease"
            title="Import Open Targets / DisGeNET Gene-Disease Associations"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="Open Targets / DisGeNET"
            replaceMode="append"
            canClear={false}
            schemaHint="Required column: gene_symbol (or target.approvedSymbol / geneSymbol). Optional: protein_name, ensembl_id, uniprot_id, pdb_id, association_score, evidence_source."
            onUploaded={() => load(query, category)}
          />
        </div>
      </details>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          load(query, category);
        }}
        className="toolbar"
      >
        <div className="topbar-search" style={{ maxWidth: 360 }}>
          <Search size={16} color="#64748b" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search gene symbol, protein name, UniProt, or PDB ID..."
          />
        </div>
        <select
          className="select"
          value={category}
          onChange={(e) => {
            setCategory(e.target.value);
            load("", e.target.value);
          }}
        >
          <option value="">All Categories</option>
          {categories.map((cat) => (
            <option key={cat} value={cat}>{cat}</option>
          ))}
        </select>
        <button type="submit" className="btn btn-primary">Search</button>
        {(query || category) && (
          <button
            type="button"
            className="btn btn-outline"
            onClick={() => {
              setQuery("");
              setCategory("");
              load("", "");
            }}
          >
            Reset
          </button>
        )}
      </form>

      {error && <div className="notice notice-error">{error}</div>}

      <div className="card">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Gene Symbol</th>
                <th>Protein Name</th>
                <th>Category</th>
                <th>UniProt</th>
                <th>PDB ID</th>
                <th>Association Score</th>
                <th>Source</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {proteins.map((p) => (
                <tr key={p.id}>
                  <td><strong>{p.gene_symbol}</strong></td>
                  <td>{p.protein_name}</td>
                  <td><span className="badge badge-teal">{p.functional_category || "Reference"}</span></td>
                  <td className="mono">{p.uniprot_id || "-"}</td>
                  <td>
                    {p.pdb_id ? (
                      <span className="badge badge-navy mono">{p.pdb_id}</span>
                    ) : (
                      <span style={{ color: "var(--text-muted)", fontSize: 12 }}>N/A</span>
                    )}
                  </td>
                  <td>{p.ivdd_association_score !== null ? p.ivdd_association_score.toFixed(3) : <span style={{ color: "var(--text-muted)" }}>Pending import</span>}</td>
                  <td>{p.evidence_source || "Reference"}</td>
                  <td style={{ maxWidth: 360, fontSize: 12.5, color: "var(--text-secondary)" }}>{p.description || "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
