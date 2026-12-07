import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { fetchHubGenes } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";
import { PendingNotice, IntegrityNotice } from "../components/StatusNotices";

export default function HubGenesPage({ onBackDashboard, onOpenWorkspace }) {
  const [data, setData] = useState(null);
  const [algorithm, setAlgorithm] = useState("Consensus");
  const [error, setError] = useState("");

  async function load(alg = algorithm) {
    try {
      const res = await fetchHubGenes(alg);
      if (res.has_data && res.results.length === 0 && alg) {
        const allRes = await fetchHubGenes("");
        setAlgorithm("");
        setData(allRes);
        return;
      }
      setData(res);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load("Consensus");
  }, []);

  const results = data?.results || [];
  const algorithms = ["Consensus", "MCC", "Degree", "Betweenness", "Closeness"];
  const chartAlg = algorithm || (results.some((r) => r.algorithm === "Consensus") ? "Consensus" : results[0]?.algorithm || "");
  const chartRows = (chartAlg ? results.filter((r) => r.algorithm === chartAlg) : results).slice(0, 14);

  return (
    <div>
      <ModuleHeader
        badge="cytoHubba Centralities • 5 Algorithms"
        title="Hub Gene Analysis"
        subtitle="Multi-method topological ranking of the 14 human IVDD targets using Consensus, Maximum Clique Centrality (MCC), Degree, Betweenness, and Closeness."
        guideText="Switch between Consensus, MCC, Degree, Betweenness, and Closeness to inspect how consistently central nodes (IL1B, IL6, TNF, SIRT1, MMP13) rank across distinct graph centrality definitions."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <IntegrityNotice message="Topological Interpretation Notice: High centrality rankings reflect connectivity within the curated 14-gene STRING v12 network (where text-mining contributes to all 69 edges). High hub rank prioritizes candidates for study; it does not prove experimental causality or clinical target validity." />

      <details className="upload-drawer" open={Boolean(data && !data.has_data)}>
        <summary>Dataset Import / Management (cytoHubba Hub Gene CSV/TSV)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="hub_genes"
            title="Import cytoHubba Hub Gene Rankings (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="Cytoscape cytoHubba"
            schemaHint="Required columns: gene_symbol (or name/node), ranking (or rank), centrality_score (or score/mcc). Optional: protein_name, algorithm, degree, betweenness, closeness."
            hasData={Boolean(data?.has_data)}
            onUploaded={() => load(algorithm)}
          />
        </div>
      </details>

      {error && <div className="notice notice-error">{error}</div>}

      {data && !data.has_data ? (
        <PendingNotice title="Hub gene analysis pending" message={data.status_message} />
      ) : data ? (
        <>
          <div className="toolbar">
            <select
              className="select"
              value={algorithm}
              onChange={(e) => {
                setAlgorithm(e.target.value);
                load(e.target.value);
              }}
            >
              <option value="">All Algorithms</option>
              {algorithms.map((alg) => (
                <option key={alg} value={alg}>{alg}</option>
              ))}
            </select>
            <span className="badge badge-teal">{results.length} Hub Gene(s)</span>
          </div>

          <div className="grid-2" style={{ marginBottom: 18 }}>
            <div className="card">
              <h3 className="card-title">Centrality Score Ranking ({chartAlg || "All"})</h3>
              <div style={{ width: "100%", height: 300 }}>
                <ResponsiveContainer>
                  <BarChart data={chartRows} margin={{ top: 10, right: 16, left: 0, bottom: 26 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="gene_symbol" angle={-28} textAnchor="end" interval={0} tick={{ fontSize: 11.5 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="centrality_score" name={chartAlg ? `${chartAlg} Score` : "Centrality Score"} fill="#0f2942" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h3 className="card-title">Hub Gene Table</h3>
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Rank</th>
                      <th>Gene Symbol</th>
                      <th>Protein Name</th>
                      <th>Algorithm</th>
                      <th>Score</th>
                      <th>Degree</th>
                      <th>MCC</th>
                      <th>Betweenness</th>
                      <th>Closeness</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.map((h) => (
                      <tr key={h.id}>
                        <td><span className="badge badge-teal">#{h.ranking}</span></td>
                        <td><strong>{h.gene_symbol}</strong></td>
                        <td>{h.protein_name || "-"}</td>
                        <td><span className="badge badge-navy">{h.algorithm}</span></td>
                        <td className="mono">{typeof h.centrality_score === "number" ? Number(h.centrality_score.toFixed(4)) : h.centrality_score}</td>
                        <td className="mono">{h.degree ?? "-"}</td>
                        <td className="mono">{h.mcc_score !== null && h.mcc_score !== undefined ? h.mcc_score.toLocaleString() : "-"}</td>
                        <td className="mono">{h.betweenness !== null && h.betweenness !== undefined ? h.betweenness.toFixed(4) : "-"}</td>
                        <td className="mono">{h.closeness !== null && h.closeness !== undefined ? h.closeness.toFixed(4) : "-"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
}
