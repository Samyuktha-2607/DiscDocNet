import React, { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { runGlobalSearch } from "../services/api";

export default function SearchPage({ initialQuery = "", embedded = false }) {
  const [query, setQuery] = useState(initialQuery);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function executeSearch(q) {
    const trimmed = (q || "").trim();
    if (!trimmed) return;
    setLoading(true);
    setError("");
    try {
      const data = await runGlobalSearch(trimmed);
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (initialQuery) {
      setQuery(initialQuery);
      executeSearch(initialQuery);
    }
  }, [initialQuery]);

  function handleSubmit(e) {
    e.preventDefault();
    executeSearch(query);
  }

  return (
    <div>
      {!embedded && (
        <div className="page-header">
          <h2 className="page-title">Global Research Search</h2>
          <p className="page-subtitle">
            Search across nutraceutical compound names, protein names, gene symbols, PDB IDs, docking records, hub genes, GO terms, and KEGG pathways.
          </p>
        </div>
      )}

      <form onSubmit={handleSubmit} className="toolbar">
        <div className="topbar-search" style={{ maxWidth: 460 }}>
          <Search size={16} color="#64748b" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Try: Curcumin, MMP13, 2AZ5, TNF, NF-kappa B..."
          />
        </div>
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? "Searching..." : "Search All Modules"}
        </button>
      </form>

      {error && <div className="notice notice-error">{error}</div>}

      {results && (
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          <div className="card">
            <h3 className="card-title">Compounds ({results.compounds.length})</h3>
            {results.compounds.length === 0 ? (
              <p style={{ margin: 0, color: "var(--text-muted)", fontSize: 13 }}>No matching compounds.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Name</th><th>PubChem CID</th><th>Formula</th><th>MW</th><th>SMILES</th></tr></thead>
                  <tbody>
                    {results.compounds.map((c) => (
                      <tr key={c.id}>
                        <td><strong>{c.name}</strong></td>
                        <td className="mono">{c.pubchem_cid}</td>
                        <td className="mono">{c.molecular_formula}</td>
                        <td>{c.molecular_weight}</td>
                        <td className="mono" style={{ maxWidth: 320, wordBreak: "break-all" }}>{c.smiles}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="card">
            <h3 className="card-title">Proteins ({results.proteins.length})</h3>
            {results.proteins.length === 0 ? (
              <p style={{ margin: 0, color: "var(--text-muted)", fontSize: 13 }}>No matching proteins.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead><tr><th>Gene Symbol</th><th>Protein Name</th><th>UniProt</th><th>PDB ID</th><th>Category</th></tr></thead>
                  <tbody>
                    {results.proteins.map((p) => (
                      <tr key={p.id}>
                        <td><strong>{p.gene_symbol}</strong></td>
                        <td>{p.protein_name}</td>
                        <td className="mono">{p.uniprot_id || "-"}</td>
                        <td className="mono">{p.pdb_id || "N/A"}</td>
                        <td>{p.functional_category}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="grid-2">
            <div className="card">
              <h3 className="card-title">Docking Results ({results.docking_results.length})</h3>
              {results.docking_results.length === 0 ? (
                <p style={{ margin: 0, color: "var(--text-muted)", fontSize: 13 }}>No matching docking records.</p>
              ) : (
                <div className="table-wrap">
                  <table>
                    <thead><tr><th>Compound</th><th>Target</th><th>Affinity (kcal/mol)</th><th>PDB</th></tr></thead>
                    <tbody>
                      {results.docking_results.map((d) => (
                        <tr key={d.id}>
                          <td>{d.compound_name}</td>
                          <td>{d.target_gene}</td>
                          <td className="mono">{d.binding_energy !== null ? d.binding_energy.toFixed(2) : "-"}</td>
                          <td className="mono">{d.pdb_id || "-"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            <div className="card">
              <h3 className="card-title">Hub Genes, GO &amp; KEGG Matches</h3>
              <p style={{ margin: "0 0 8px", fontSize: 13, color: "var(--text-secondary)" }}>
                Hub Genes: <strong>{results.hub_genes.length}</strong> &bull; GO Terms: <strong>{results.go_results.length}</strong> &bull; KEGG Pathways: <strong>{results.kegg_results.length}</strong>
              </p>
              {results.hub_genes.map((h) => (
                <div key={`h-${h.id}`} style={{ fontSize: 13, marginBottom: 4 }}>
                  <span className="badge badge-teal">Hub #{h.ranking}</span> <strong>{h.gene_symbol}</strong> ({h.algorithm}: {h.centrality_score})
                </div>
              ))}
              {results.go_results.map((g) => (
                <div key={`g-${g.id}`} style={{ fontSize: 13, marginBottom: 4 }}>
                  <span className="badge badge-navy">{g.category}</span> {g.term_id} — {g.term_name}
                </div>
              ))}
              {results.kegg_results.map((k) => (
                <div key={`k-${k.id}`} style={{ fontSize: 13, marginBottom: 4 }}>
                  <span className="badge badge-navy">{k.pathway_id}</span> {k.pathway_name}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
