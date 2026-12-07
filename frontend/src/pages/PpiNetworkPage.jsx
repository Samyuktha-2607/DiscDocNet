import React, { useCallback, useEffect, useState } from "react";
import { Network } from "lucide-react";
import { fetchPPINetwork } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";
import PpiGraph from "../components/PpiGraph";
import { PendingNotice, IntegrityNotice } from "../components/StatusNotices";

export default function PpiNetworkPage({ onBackDashboard, onOpenWorkspace }) {
  const [network, setNetwork] = useState(null);
  const [minScore, setMinScore] = useState("");
  const [experimentalOnly, setExperimentalOnly] = useState(false);
  const [selectedNode, setSelectedNode] = useState(null);
  const [error, setError] = useState("");

  const load = useCallback(async (scoreVal = minScore) => {
    try {
      const data = await fetchPPINetwork(scoreVal);
      setNetwork(data);
    } catch (err) {
      setError(err.message);
    }
  }, [minScore]);

  useEffect(() => {
    load("");
  }, []);

  const rawEdges = network?.edges || [];
  const expCount = rawEdges.filter((e) => (e.experimental_score || 0) > 0).length;
  const predOnlyCount = rawEdges.length - expCount;
  const displayedEdges = experimentalOnly ? rawEdges.filter((e) => (e.experimental_score || 0) > 0) : rawEdges;
  const displayedNodes = experimentalOnly
    ? (network?.nodes || []).map((n) => ({
        ...n,
        degree: displayedEdges.filter((e) => e.source === n.id || e.target === n.id).length,
      }))
    : network?.nodes || [];

  return (
    <div>
      <ModuleHeader
        badge="STRING v12 • 14 Nodes / 69 Edges"
        title="Protein–Protein Interaction (PPI) Network"
        subtitle="Interactive Cytoscape.js network explorer distinguishing experimentally supported interactions (solid teal) from predicted/text-mining associations (dashed gray)."
        guideText="Click any protein node to inspect its degree, Top-5 hub status, and directly connected neighbors. Toggle Experimental Only or raise the minimum STRING combined score to focus on high-confidence physical/assay evidence."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <IntegrityNotice message="Evidence Channel Notice: STRING v12 combined scores aggregate experimental assays (escore), curated databases (dscore), co-expression (ascore), and literature text-mining (tscore). Predicted edges without experimental support (escore = 0) represent computational/co-citation associations rather than confirmed direct physical binding." />

      <details className="upload-drawer" open={Boolean(network && !network.has_data)}>
        <summary>Dataset Import / Management (STRING / Cytoscape PPI Upload)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="ppi"
            title="Import STRING / Cytoscape PPI Network (CSV, TSV, or JSON)"
            acceptedFormats=".csv,.tsv,.txt,.json"
            defaultSource="STRING v12"
            schemaHint="CSV/TSV columns: protein_a (or #node1), protein_b (or node2), optional combined_score. JSON: { edges: [{ protein_a, protein_b, combined_score }] }."
            hasData={Boolean(network?.has_data)}
            onUploaded={() => {
              setSelectedNode(null);
              load(minScore);
            }}
          />
        </div>
      </details>

      {error && <div className="notice notice-error">{error}</div>}

      {network && !network.has_data ? (
        <PendingNotice title="PPI network pending" message={network.status_message} />
      ) : network ? (
        <>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              load(minScore);
            }}
            className="toolbar"
          >
            <span className="badge badge-navy">{displayedNodes.length} Protein Nodes</span>
            <span className="badge badge-teal">{displayedEdges.length} Displayed Edges</span>
            <span className="badge badge-green">Experimental (escore &gt; 0): {expCount}</span>
            <span className="badge badge-amber">Predicted Only: {predOnlyCount}</span>
            <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 13 }}>
              <input
                type="checkbox"
                checked={experimentalOnly}
                onChange={(e) => {
                  setExperimentalOnly(e.target.checked);
                  setSelectedNode(null);
                }}
              />
              Experimental Only
            </label>
            <input
              type="number"
              step="0.05"
              min="0"
              max="1"
              className="input"
              value={minScore}
              onChange={(e) => setMinScore(e.target.value)}
              placeholder="Min combined score (e.g. 0.4)"
              style={{ width: 220 }}
            />
            <button type="submit" className="btn btn-primary">Apply Confidence Filter</button>
            {minScore && (
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => {
                  setMinScore("");
                  load("");
                }}
              >
                Reset
              </button>
            )}
          </form>

          <div className="grid-2" style={{ gridTemplateColumns: "2fr 1fr" }}>
            <div className="card">
              <h3 className="card-title"><Network size={17} /> Interactive Interactome (Cytoscape.js)</h3>
              <PpiGraph nodes={displayedNodes} edges={displayedEdges} onSelectNode={setSelectedNode} />
            </div>

            <div className="card">
              <h3 className="card-title">Selected Protein Details</h3>
              {!selectedNode ? (
                <p style={{ color: "var(--text-secondary)", fontSize: 13.5, margin: 0 }}>
                  Click any node in the graph to inspect its protein metadata, degree centrality, hub status, and directly connected neighbors.
                </p>
              ) : (
                <div>
                  <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 10, flexWrap: "wrap" }}>
                    <strong style={{ fontSize: 18, color: "var(--navy-900)" }}>{selectedNode.label}</strong>
                    {selectedNode.is_hub && (
                      <span className="badge badge-teal">Hub Rank #{selectedNode.hub_rank}</span>
                    )}
                    <span className="badge badge-navy">Degree: {selectedNode.degree}</span>
                  </div>
                  <div className="table-wrap" style={{ marginBottom: 14 }}>
                    <table>
                      <tbody>
                        <tr><th>Protein Name</th><td>{selectedNode.protein_name}</td></tr>
                        <tr><th>Category</th><td>{selectedNode.functional_category}</td></tr>
                        <tr><th>PDB ID</th><td className="mono">{selectedNode.pdb_id}</td></tr>
                      </tbody>
                    </table>
                  </div>
                  <h4 style={{ margin: "0 0 8px", fontSize: 13.5, color: "var(--navy-900)" }}>
                    Connected Proteins ({selectedNode.neighbors?.length || 0})
                  </h4>
                  <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    {(selectedNode.neighbors || []).map((nb) => (
                      <span key={nb.id} className="badge badge-navy">{nb.label}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
}
