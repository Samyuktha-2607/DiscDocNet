import React, { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { FlaskConical, Dna, Activity, Network, Award, Route, CheckCircle2, Clock } from "lucide-react";
import { fetchDashboard } from "../services/api";
import { IntegrityNotice } from "../components/StatusNotices";

const TEAL_NAVY_PALETTE = ["#0f2942", "#0f766e", "#1d4ed8", "#0d9488", "#334155", "#0284c7", "#115e59"];

export default function DashboardPage({ onNavigate }) {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDashboard()
      .then(setStats)
      .catch((err) => setError(err.message));
  }, []);

  if (error) return <div className="notice notice-error">Failed to load dashboard: {error}</div>;
  if (!stats) return <div className="card">Loading DiscDockNet dashboard...</div>;

  const pipelineSteps = [
    { label: "Reference Nutraceuticals (SDF)", ready: true, detail: `${stats.compounds_count} compounds loaded`, tab: "compounds" },
    { label: "IVDD Protein Target Catalog", ready: true, detail: `${stats.proteins_count} reference proteins`, tab: "proteins" },
    { label: "Molecular Docking (AutoDock 4.2.6)", ready: stats.docking_performed, detail: stats.docking_performed ? `${stats.docking_status_counts?.completed ?? stats.docking_records_count} completed, ${stats.docking_status_counts?.failed ?? 0} failed, ${stats.docking_status_counts?.incomplete ?? 0} incomplete` : "Docking analysis pending", tab: "docking" },
    { label: "STRING PPI Network", ready: stats.ppi_imported, detail: stats.ppi_imported ? `${stats.ppi_edges_count} interaction edges` : "Awaiting CSV/TSV/JSON upload", tab: "ppi" },
    { label: "cytoHubba Hub Genes", ready: stats.hub_genes_imported, detail: stats.hub_genes_imported ? `${stats.hub_genes_count} ranked genes` : "Awaiting cytoHubba upload", tab: "hubs" },
    { label: "GO Enrichment (BP/MF/CC)", ready: stats.go_imported, detail: stats.go_imported ? `${stats.significant_go_terms_count ?? 0} significant / ${stats.go_terms_count} total` : "Awaiting GO CSV/TSV upload", tab: "go" },
    { label: "KEGG Pathway Enrichment", ready: stats.kegg_imported, detail: stats.kegg_imported ? `${stats.significant_pathways_count} significant / ${stats.kegg_pathways_count} total` : "Awaiting KEGG CSV/TSV upload", tab: "kegg" },
  ];

  return (
    <div>
      <div className="page-header">
        <div style={{ display: "flex", gap: 8, marginBottom: 8, flexWrap: "wrap" }}>
          <span className="badge badge-navy">Intervertebral Disc Degeneration (IVDD)</span>
          <span className="badge badge-teal">Network Pharmacology &amp; Docking Platform</span>
        </div>
        <h2 className="page-title">{stats.project_title}</h2>
        <p className="page-subtitle">{stats.project_description}</p>
      </div>

      <IntegrityNotice message="Scientific Integrity Policy: Reference compound descriptors and IVDD protein metadata are preloaded for study organization. Molecular docking scores, PPI edges, hub genes, GO terms, and KEGG pathway significance remain empty/pending until verified datasets are imported." />

      <div className="stats-grid">
        <div className="stat-card" onClick={() => onNavigate("compounds")} style={{ cursor: "pointer" }}>
          <div className="stat-label"><FlaskConical size={14} /> Nutraceutical Compounds</div>
          <div className="stat-value">{stats.compounds_count}</div>
          <div className="stat-foot">Curcumin, Quercetin, Resveratrol, Melatonin, Baicalein</div>
        </div>
        <div className="stat-card teal" onClick={() => onNavigate("proteins")} style={{ cursor: "pointer" }}>
          <div className="stat-label"><Dna size={14} /> IVDD Target Proteins</div>
          <div className="stat-value">{stats.proteins_count}</div>
          <div className="stat-foot">{stats.compound_target_count} imported compound-target links</div>
        </div>
        <div className="stat-card" onClick={() => onNavigate("docking")} style={{ cursor: "pointer" }}>
          <div className="stat-label"><Activity size={14} /> Docking Records</div>
          <div className="stat-value">{stats.docking_records_count}</div>
          <div className="stat-foot">
            {stats.docking_performed
              ? `${stats.docking_status_counts?.completed ?? 0} succeeded · ${stats.docking_status_counts?.failed ?? 0} failed · ${stats.docking_status_counts?.incomplete ?? 0} incomplete`
              : "Docking analysis pending"}
          </div>
        </div>
        <div className="stat-card teal" onClick={() => onNavigate("hubs")} style={{ cursor: "pointer" }}>
          <div className="stat-label"><Award size={14} /> Hub Genes Identified</div>
          <div className="stat-value">{stats.hub_genes_count}</div>
          <div className="stat-foot">
            {stats.hub_genes_imported ? `${stats.ppi_edges_count} PPI edges` : "cytoHubba import pending"}
          </div>
        </div>
        <div className="stat-card" onClick={() => onNavigate("kegg")} style={{ cursor: "pointer" }}>
          <div className="stat-label"><Route size={14} /> Significant Pathways</div>
          <div className="stat-value">{stats.significant_pathways_count}</div>
          <div className="stat-foot">
            {stats.kegg_imported ? `Out of ${stats.kegg_pathways_count} imported KEGG pathways` : "KEGG enrichment pending"}
          </div>
        </div>
      </div>

      <div className="grid-2" style={{ marginBottom: 18 }}>
        <div className="card">
          <h3 className="card-title">Nutraceutical Physicochemical Profile (MW vs. TPSA)</h3>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={stats.compounds_overview} margin={{ top: 10, right: 16, left: 0, bottom: 8 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="molecular_weight" name="Molecular Weight (g/mol)" fill="#0f2942" radius={[6, 6, 0, 0]} />
                <Bar dataKey="tpsa" name="TPSA (Å²)" fill="#0d9488" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 className="card-title">IVDD-Associated Proteins by Biological Category</h3>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart
                data={stats.proteins_by_category}
                layout="vertical"
                margin={{ top: 6, right: 20, left: 20, bottom: 6 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis type="number" allowDecimals={false} tick={{ fontSize: 12 }} />
                <YAxis type="category" dataKey="category" width={155} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="count" name="Proteins" radius={[0, 6, 6, 0]}>
                  {stats.proteins_by_category.map((_, idx) => (
                    <Cell key={idx} fill={TEAL_NAVY_PALETTE[idx % TEAL_NAVY_PALETTE.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card">
          <h3 className="card-title"><Network size={16} /> Analysis Workflow Status</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Research Stage</th>
                  <th>Status</th>
                  <th>Summary</th>
                </tr>
              </thead>
              <tbody>
                {pipelineSteps.map((step) => (
                  <tr key={step.label} onClick={() => onNavigate(step.tab)} style={{ cursor: "pointer" }}>
                    <td><strong>{step.label}</strong></td>
                    <td>
                      {step.ready ? (
                        <span className="badge badge-green"><CheckCircle2 size={12} /> Ready</span>
                      ) : (
                        <span className="badge badge-amber"><Clock size={12} /> Pending</span>
                      )}
                    </td>
                    <td>{step.detail}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card">
          <h3 className="card-title">Recent Dataset Imports</h3>
          {stats.recent_uploads.length === 0 ? (
            <p style={{ color: "var(--text-secondary)", fontSize: 13.5, margin: 0 }}>
              No external result files have been imported yet. Use the upload panels inside Docking, PPI Network, Hub Genes, GO, or KEGG modules to import your CSV/TSV/JSON files.
            </p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Dataset</th>
                    <th>Filename</th>
                    <th>Source</th>
                    <th>Rows</th>
                  </tr>
                </thead>
                <tbody>
                  {stats.recent_uploads.map((u) => (
                    <tr key={u.id}>
                      <td><span className="badge badge-navy">{u.dataset_type}</span></td>
                      <td className="mono">{u.original_filename}</td>
                      <td>{u.source}</td>
                      <td>{u.row_count}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
