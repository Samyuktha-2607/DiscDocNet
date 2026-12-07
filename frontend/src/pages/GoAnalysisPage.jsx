import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { fetchGOResults } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";
import { PendingNotice, IntegrityNotice } from "../components/StatusNotices";

const CATEGORY_LABELS = {
  "": "All Categories",
  BP: "Biological Process (BP)",
  MF: "Molecular Function (MF)",
  CC: "Cellular Component (CC)",
};

export default function GoAnalysisPage({ onBackDashboard, onOpenWorkspace }) {
  const [data, setData] = useState(null);
  const [category, setCategory] = useState("");
  const [significantOnly, setSignificantOnly] = useState(false);
  const [rowLimit, setRowLimit] = useState(50);
  const [error, setError] = useState("");

  async function load(cat = category) {
    try {
      const res = await fetchGOResults(cat);
      setData(res);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load("");
  }, []);

  const allResults = data?.results || [];
  const filtered = significantOnly ? allResults.filter((r) => r.is_significant) : allResults;
  const displayed = rowLimit > 0 ? filtered.slice(0, rowLimit) : filtered;
  const sigCount = allResults.filter((r) => r.is_significant).length;

  const chartData = filtered.slice(0, 15).map((r) => {
    const scoreVal = r.fdr !== null && r.fdr > 0 ? r.fdr : r.p_value;
    return {
      term: r.term_name.length > 34 ? `${r.term_name.slice(0, 34)}…` : r.term_name,
      negLog10FDR: scoreVal > 0 ? Number((-Math.log10(scoreVal)).toFixed(2)) : 0,
      gene_count: r.gene_count,
    };
  });

  return (
    <div>
      <ModuleHeader
        badge="g:Profiler GOSt • Custom 1,896-Gene BG"
        title="Gene Ontology (GO) Enrichment Analysis"
        subtitle="Hypergeometric over-representation across Biological Process (BP), Molecular Function (MF), and Cellular Component (CC) using the 14 IVDD targets against the 1,896-gene Open Targets IVDD protein-coding background (BH FDR < 0.05)."
        guideText="Explore which biological processes, molecular functions, and cellular compartments are enriched beyond the broader IVDD disease background. Toggle Significant only (FDR < 0.05) or switch BP/MF/CC tabs to inspect both significant and non-significant terms."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <IntegrityNotice message="Statistical Scope & Exploratory Notice: GO enrichment evaluates the 14 curated IVDD targets against the study-matched 1,896-gene IVDD background (domain_scope=custom_annotated). Non-significant terms are retained cleanly; GO:MF and GO:CC yield 0 terms passing FDR < 0.05 against this disease-matched background. Enrichment is exploratory and does not prove causal activity." />

      <details className="upload-drawer" open={Boolean(data && !data.has_data)}>
        <summary>Dataset Import / Management (Upload or Replace GO CSV/TSV)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="go"
            title="Import GO Enrichment Results (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="g:Profiler GOSt (custom_annotated)"
            schemaHint="Required columns: category (BP/MF/CC), term_id, term_name, gene_count, p_value. Optional: fdr, gene_ratio, background_ratio, fold_enrichment, genes."
            hasData={Boolean(data?.has_data)}
            onUploaded={() => load(category)}
          />
        </div>
      </details>

      {error && <div className="notice notice-error">{error}</div>}

      {data && !data.has_data ? (
        <PendingNotice title="GO enrichment pending" message={data.status_message} />
      ) : data ? (
        <>
          <div className="toolbar">
            {["", "BP", "MF", "CC"].map((cat) => (
              <button
                key={cat || "ALL"}
                type="button"
                className={`btn ${category === cat ? "btn-primary" : "btn-outline"}`}
                onClick={() => {
                  setCategory(cat);
                  load(cat);
                }}
              >
                {CATEGORY_LABELS[cat]}
                {cat && ` (${data.counts_by_category?.[cat] ?? 0})`}
              </button>
            ))}
            <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 13 }}>
              <input
                type="checkbox"
                checked={significantOnly}
                onChange={(e) => setSignificantOnly(e.target.checked)}
              />
              Significant only (FDR &lt; 0.05)
            </label>
            <span className="badge badge-teal">{sigCount} Significant (FDR &lt; 0.05)</span>
            <span className="badge badge-amber">{allResults.length - sigCount} Not Significant</span>
            <select
              className="select"
              value={rowLimit}
              onChange={(e) => setRowLimit(Number(e.target.value))}
              style={{ width: 130 }}
            >
              <option value={50}>Show Top 50</option>
              <option value={200}>Show Top 200</option>
              <option value={0}>Show All ({filtered.length})</option>
            </select>
          </div>

          {category && sigCount === 0 && (
            <div className="notice notice-warning" style={{ marginBottom: 16 }}>
              No {CATEGORY_LABELS[category]} terms pass Benjamini–Hochberg FDR &lt; 0.05 under the 1,896-gene IVDD background. Top non-significant exploratory terms remain listed below for transparency.
            </div>
          )}

          {chartData.length > 0 && (
            <div className="card" style={{ marginBottom: 18 }}>
              <h3 className="card-title">Top GO Terms by Significance (-log₁₀ FDR)</h3>
              <div style={{ width: "100%", height: 340 }}>
                <ResponsiveContainer>
                  <BarChart data={chartData} layout="vertical" margin={{ top: 8, right: 20, left: 20, bottom: 8 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis type="number" tick={{ fontSize: 12 }} />
                    <YAxis type="category" dataKey="term" width={230} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="negLog10FDR" name="-log10(FDR)" fill="#0d9488" radius={[0, 6, 6, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          <div className="card">
            <h3 className="card-title">GO Enrichment Table (Showing {displayed.length} of {filtered.length})</h3>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Ontology</th>
                    <th>GO Term ID</th>
                    <th>Term Name</th>
                    <th>Count</th>
                    <th>GeneRatio</th>
                    <th>BgRatio</th>
                    <th>P-Value</th>
                    <th>FDR</th>
                    <th>Status</th>
                    <th>Genes</th>
                  </tr>
                </thead>
                <tbody>
                  {displayed.map((g) => (
                    <tr key={g.id}>
                      <td><span className="badge badge-navy">{g.category}</span></td>
                      <td className="mono">{g.term_id}</td>
                      <td>{g.term_name}</td>
                      <td>{g.gene_count}</td>
                      <td className="mono">{g.gene_ratio || "-"}</td>
                      <td className="mono">{g.background_ratio || "-"}</td>
                      <td className="mono">{g.p_value.toExponential(2)}</td>
                      <td className="mono">{g.fdr !== null ? g.fdr.toExponential(2) : "-"}</td>
                      <td>
                        {g.is_significant ? (
                          <span className="badge badge-green">Significant</span>
                        ) : (
                          <span className="badge badge-amber">Not Significant</span>
                        )}
                      </td>
                      <td className="mono" style={{ maxWidth: 260, fontSize: 11.5 }}>{g.genes || "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : null}
    </div>
  );
}
