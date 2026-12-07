import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { fetchKEGGResults } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";
import { PendingNotice, IntegrityNotice } from "../components/StatusNotices";

export default function KeggAnalysisPage({ onBackDashboard, onOpenWorkspace }) {
  const [data, setData] = useState(null);
  const [significantOnly, setSignificantOnly] = useState(false);
  const [error, setError] = useState("");

  async function load(sig = significantOnly) {
    try {
      const res = await fetchKEGGResults(sig);
      setData(res);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load(false);
  }, []);

  const results = data?.results || [];
  const notSigCount = results.filter((r) => !r.is_significant).length;
  const chartData = results.slice(0, 14).map((r) => {
    const scoreVal = r.fdr !== null && r.fdr > 0 ? r.fdr : r.p_value;
    return {
      pathway: r.pathway_name.length > 34 ? `${r.pathway_name.slice(0, 34)}…` : r.pathway_name,
      negLog10FDR: scoreVal > 0 ? Number((-Math.log10(scoreVal)).toFixed(2)) : 0,
      gene_count: r.gene_count,
    };
  });

  return (
    <div>
      <ModuleHeader
        badge="KEGG hsa • 46 Significant / 127 Tested"
        title="KEGG Pathway Enrichment Analysis"
        subtitle="Hypergeometric KEGG pathway enrichment across the 14 curated IVDD targets (12/14 KEGG-annotated; ACAN & ADAMTS5 unannotated in human KEGG) against the 1,365 KEGG-annotated subset of the 1,896-gene IVDD background."
        guideText="Filter by Benjamini–Hochberg FDR < 0.05 and inspect GeneRatio, BgRatio, Fold Enrichment, and mapped gene lists across signaling pathways (IL-17, TNF, NOD-like receptor, NF-κB, Toll-like receptor)."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <IntegrityNotice message="Exploratory Pathway Notice: Significance requires Benjamini–Hochberg FDR < 0.05 under the custom IVDD background. Shared NF-κB/cytokine cassettes can enrich broad disease/infection maps without implying infectious etiology; enrichment does not establish experimental pathway activation or inhibition." />

      <details className="upload-drawer" open={Boolean(data && !data.has_data)}>
        <summary>Dataset Import / Management (Upload or Replace KEGG CSV/TSV)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="kegg"
            title="Import KEGG Pathway Enrichment Results (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="KEGG / clusterProfiler"
            schemaHint="Required columns: pathway_id, pathway_name, gene_count, p_value. Optional: category, fdr, fold_enrichment, genes."
            hasData={Boolean(data?.has_data)}
            onUploaded={() => load(significantOnly)}
          />
        </div>
      </details>

      {error && <div className="notice notice-error">{error}</div>}

      {data && !data.has_data && (
        <>
          <PendingNotice title="KEGG enrichment analysis pending" message={data.status_message} />
          <div className="card">
            <h3 className="card-title">Reference IVDD Pathway Categories (Not Yet Tested for Significance)</h3>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>KEGG ID</th>
                    <th>Pathway Name</th>
                    <th>Context</th>
                    <th>Statistical Status</th>
                  </tr>
                </thead>
                <tbody>
                  {(data.reference_categories || []).map((ref) => (
                    <tr key={ref.pathway_id}>
                      <td className="mono">{ref.pathway_id}</td>
                      <td><strong>{ref.pathway_name}</strong></td>
                      <td style={{ fontSize: 12.5, color: "var(--text-secondary)" }}>{ref.relevance_note}</td>
                      <td><span className="badge badge-amber">{ref.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      {data && data.has_data && (
        <>
          <div className="toolbar">
            <label style={{ display: "inline-flex", alignItems: "center", gap: 7, fontSize: 13.5, cursor: "pointer" }}>
              <input
                type="checkbox"
                checked={significantOnly}
                onChange={(e) => {
                  setSignificantOnly(e.target.checked);
                  load(e.target.checked);
                }}
              />
              Show statistically significant pathways only (FDR &lt; 0.05)
            </label>
            <span className="badge badge-teal">{data.significant_count} Significant</span>
            <span className="badge badge-amber">{notSigCount} Not Significant</span>
          </div>

          {chartData.length > 0 && (
            <div className="card" style={{ marginBottom: 18 }}>
              <h3 className="card-title">Top KEGG Pathways (-log₁₀ FDR)</h3>
              <div style={{ width: "100%", height: 320 }}>
                <ResponsiveContainer>
                  <BarChart data={chartData} layout="vertical" margin={{ top: 8, right: 20, left: 20, bottom: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" tick={{ fontSize: 12 }} />
                    <YAxis type="category" dataKey="pathway" width={240} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="negLog10FDR" name="-log10(FDR)" fill="#0f2942" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          <div className="card">
            <h3 className="card-title">KEGG Enrichment Table ({results.length})</h3>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Pathway ID</th>
                    <th>Pathway Name</th>
                    <th>Count</th>
                    <th>GeneRatio</th>
                    <th>BgRatio</th>
                    <th>Fold Enr.</th>
                    <th>P-Value</th>
                    <th>FDR</th>
                    <th>Status</th>
                    <th>Gene List</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((k) => (
                    <tr key={k.id}>
                      <td className="mono">{k.pathway_id}</td>
                      <td><strong>{k.pathway_name}</strong></td>
                      <td>{k.gene_count}</td>
                      <td className="mono">{k.gene_ratio || "-"}</td>
                      <td className="mono">{k.background_ratio || "-"}</td>
                      <td className="mono">{k.fold_enrichment !== null ? k.fold_enrichment.toFixed(2) : "-"}</td>
                      <td className="mono">{k.p_value.toExponential(2)}</td>
                      <td className="mono">{k.fdr !== null ? k.fdr.toExponential(2) : "-"}</td>
                      <td>
                        {k.is_significant ? (
                          <span className="badge badge-green">Significant</span>
                        ) : (
                          <span className="badge badge-amber">Not Significant</span>
                        )}
                      </td>
                      <td className="mono" style={{ maxWidth: 260, fontSize: 11.5 }}>{k.genes || "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
