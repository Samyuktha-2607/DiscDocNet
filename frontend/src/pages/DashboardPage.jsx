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
import {
  FlaskConical,
  Dna,
  Activity,
  Award,
  Route,
  ArrowRight,
  ChevronRight,
  Database,
} from "lucide-react";
import { fetchDashboard } from "../services/api";
import { IntegrityNotice } from "../components/StatusNotices";

const TEAL_NAVY_PALETTE = ["#0f2942", "#0f766e", "#1d4ed8", "#0d9488", "#334155", "#0284c7", "#115e59"];

const WORKFLOW_STEPS = [
  { id: "compounds", step: "01", title: "Data Collection" },
  { id: "docking", step: "02", title: "Molecular Docking" },
  { id: "ppi", step: "03", title: "PPI Analysis" },
  { id: "hubs", step: "04", title: "Hub Identification" },
  { id: "go", step: "05", title: "GO and KEGG Enrichment" },
];

export default function DashboardPage({ onNavigate }) {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDashboard()
      .then(setStats)
      .catch((err) => setError(err.message));
  }, []);

  if (error) return <div className="notice notice-error">Failed to load dashboard: {error}</div>;
  if (!stats) return <div className="card">Loading DiscDockNet research dashboard...</div>;

  return (
    <div className="dashboard-clean">
      <header className="dashboard-welcome">
        <span className="badge badge-teal" style={{ marginBottom: 8 }}>
          Intervertebral Disc Degeneration (IVDD)
        </span>
        <h2 className="page-title">DiscDockNet Research Dashboard</h2>
        <p className="page-subtitle dashboard-lead">
          Integrated workspace summarizing validated nutraceutical docking, IVDD protein targets, STRING interaction topology, hub genes, and pathway enrichment.
        </p>
      </header>

      <div className="stats-grid stats-grid-5">
        <div className="stat-card stat-card-interactive" onClick={() => onNavigate("compounds")}>
          <div className="stat-label"><FlaskConical size={14} /> Nutraceutical Compounds</div>
          <div className="stat-value">{stats.compounds_count}</div>
          <div className="stat-foot">Curcumin, Quercetin, Resveratrol, Melatonin, Baicalein</div>
        </div>
        <div className="stat-card teal stat-card-interactive" onClick={() => onNavigate("proteins")}>
          <div className="stat-label"><Dna size={14} /> IVDD Targets</div>
          <div className="stat-value">{stats.proteins_count}</div>
          <div className="stat-foot">{stats.compound_target_count} imported compound-target links</div>
        </div>
        <div className="stat-card stat-card-interactive" onClick={() => onNavigate("docking")}>
          <div className="stat-label"><Activity size={14} /> Docking Records</div>
          <div className="stat-value">{stats.docking_records_count}</div>
          <div className="stat-foot">
            {stats.docking_performed
              ? `${stats.docking_status_counts?.completed ?? 0} succeeded · ${stats.docking_status_counts?.failed ?? 0} failed · ${stats.docking_status_counts?.incomplete ?? 0} incomplete`
              : "Docking analysis pending"}
          </div>
        </div>
        <div className="stat-card teal stat-card-interactive" onClick={() => onNavigate("hubs")}>
          <div className="stat-label"><Award size={14} /> Hub Genes</div>
          <div className="stat-value">{stats.hub_genes_count}</div>
          <div className="stat-foot">
            {stats.hub_genes_imported ? `${stats.ppi_edges_count} STRING PPI edges` : "cytoHubba import pending"}
          </div>
        </div>
        <div className="stat-card stat-card-interactive" onClick={() => onNavigate("kegg")}>
          <div className="stat-label"><Route size={14} /> Significant Pathways</div>
          <div className="stat-value">{stats.significant_pathways_count}</div>
          <div className="stat-foot">
            {stats.kegg_imported ? `Out of ${stats.kegg_pathways_count} imported KEGG pathways` : "KEGG enrichment pending"}
          </div>
        </div>
      </div>

      <section className="card workflow-compact-card" aria-label="Research Workflow">
        <div className="workflow-compact-head">
          <h3 className="card-title" style={{ margin: 0 }}>Research Workflow</h3>
          <span className="workflow-compact-meta">Click any stage to view details</span>
        </div>
        <div className="workflow-compact-strip">
          {WORKFLOW_STEPS.map((st, idx) => (
            <React.Fragment key={st.step}>
              <button
                type="button"
                className="workflow-compact-node"
                onClick={() => onNavigate(st.id)}
              >
                <span className="workflow-compact-num">{st.step}</span>
                <span className="workflow-compact-title">{st.title}</span>
              </button>
              {idx < WORKFLOW_STEPS.length - 1 && (
                <ChevronRight size={16} className="workflow-arrow" aria-hidden="true" />
              )}
            </React.Fragment>
          ))}
        </div>
      </section>

      <div className="grid-2 dashboard-charts-row">
        <div className="card">
          <h3 className="card-title">Nutraceutical Physicochemical Profile (MW vs. TPSA)</h3>
          <div style={{ width: "100%", height: 250 }}>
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
          <div style={{ width: "100%", height: 250 }}>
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

      <section className="card dashboard-activity-card">
        <div className="workflow-compact-head" style={{ marginBottom: 12 }}>
          <h3 className="card-title" style={{ margin: 0 }}>
            <Database size={16} /> Recent Dataset Summary
          </h3>
          <button type="button" className="btn btn-outline btn-sm" onClick={() => onNavigate("workspace")}>
            Open Data Workspace <ArrowRight size={13} />
          </button>
        </div>

        {stats.recent_uploads.length === 0 ? (
          <p style={{ color: "var(--text-secondary)", fontSize: 13.5, margin: 0 }}>
            No external result files have been imported yet. Use Data Workspace to import or export datasets.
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
      </section>

      <IntegrityNotice message="Scientific Integrity Policy: All docking scores, PPI edges, hub gene rankings, and GO/KEGG statistics reflect verified database records without fabricated values or automated clinical claims." />
    </div>
  );
}
