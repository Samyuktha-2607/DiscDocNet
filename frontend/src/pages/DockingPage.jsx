import React, { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { fetchDocking } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";
import { PendingNotice, IntegrityNotice } from "../components/StatusNotices";

const STATUS_BADGE = {
  completed: { cls: "badge badge-green", label: "Completed" },
  failed: { cls: "badge badge-red", label: "Failed" },
  incomplete: { cls: "badge badge-amber", label: "Incomplete" },
};

export default function DockingPage({ onBackDashboard, onOpenWorkspace }) {
  const [data, setData] = useState(null);
  const [compoundFilter, setCompoundFilter] = useState("");
  const [proteinFilter, setProteinFilter] = useState("");
  const [error, setError] = useState("");

  async function load(comp = compoundFilter, prot = proteinFilter) {
    try {
      const res = await fetchDocking(comp, prot);
      setData(res);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load("", "");
  }, []);

  const results = data?.results || [];
  const counts = data?.status_counts || { completed: 0, failed: 0, incomplete: 0 };
  const completedResults = results.filter((r) => (r.status || "completed").toLowerCase() === "completed" && r.binding_energy !== null);
  const chartData = completedResults.slice(0, 25).map((r) => ({
    pair: `${r.compound_name.slice(0, 4)}→${r.target_gene}`,
    fullPair: `${r.compound_name} → ${r.target_gene} (${r.pdb_id || ""})`,
    binding_energy: r.binding_energy,
  }));

  return (
    <div>
      <ModuleHeader
        badge="AutoDock 4.2.6 • 25 Validated Pairs"
        title="Molecular Docking Results (AutoDock 4.2.6)"
        subtitle="Predicted binding energies, estimated inhibition constants (Ki), hydrogen bonds, and 3D pocket interaction summaries across the 5 positive-control-validated targets."
        guideText="More negative binding energies (kcal/mol) indicate stronger predicted scoring-function affinity within the same receptor pocket. Filter by compound or target gene to inspect H-bonds, metal/cofactor contacts, and LGA cluster convergence."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <IntegrityNotice message="Computational Prediction Notice: Docking scores are predicted binding energies, not experimentally measured affinities. Do not compare scores across different target proteins as directly equivalent affinities, and do not interpret docking scores alone as proof of inhibition or clinical efficacy." />

      <details className="upload-drawer" open={Boolean(data && !data.docking_performed)}>
        <summary>Dataset Import / Management (Upload or Replace Docking CSV/TSV)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="docking"
            title="Import Molecular Docking Dataset (CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="AutoDock 4.2.6"
            schemaHint="Required columns: compound_name, target_gene, binding_energy. Optional: pdb_id, docking_software, rmsd, inhibition_constant_ki, hydrogen_bonds, interacting_residues, interaction_details, status."
            hasData={Boolean(data?.docking_performed)}
            onUploaded={() => load(compoundFilter, proteinFilter)}
          />
        </div>
      </details>

      {error && <div className="notice notice-error">{error}</div>}

      {data && !data.docking_performed ? (
        <PendingNotice title="Docking analysis pending" message={data.status_message} />
      ) : (
        <>
          <div className="toolbar" style={{ marginBottom: 12 }}>
            <span className="badge badge-green">Completed: {counts.completed ?? 0}</span>
            <span className="badge badge-red">Failed: {counts.failed ?? 0}</span>
            <span className="badge badge-amber">Incomplete: {counts.incomplete ?? 0}</span>
            <span className="badge badge-navy">Displayed: {results.length}</span>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              load(compoundFilter, proteinFilter);
            }}
            className="toolbar"
          >
            <select
              className="select"
              value={compoundFilter}
              onChange={(e) => {
                setCompoundFilter(e.target.value);
                load(e.target.value, proteinFilter);
              }}
            >
              <option value="">All Compounds</option>
              <option value="Curcumin">Curcumin</option>
              <option value="Quercetin">Quercetin</option>
              <option value="Resveratrol">Resveratrol</option>
              <option value="Melatonin">Melatonin</option>
              <option value="Baicalein">Baicalein</option>
            </select>
            <select
              className="select"
              value={proteinFilter}
              onChange={(e) => {
                setProteinFilter(e.target.value);
                load(compoundFilter, e.target.value);
              }}
            >
              <option value="">All Targets</option>
              <option value="MMP13">MMP13 (2OW9)</option>
              <option value="IL1B">IL1B (8C3U)</option>
              <option value="IKBKB">IKBKB (4KIK)</option>
              <option value="NLRP3">NLRP3 (9HG4)</option>
              <option value="SIRT1">SIRT1 (4I5I)</option>
            </select>
            <input
              type="text"
              className="input"
              value={proteinFilter}
              onChange={(e) => setProteinFilter(e.target.value)}
              placeholder="Or type gene / protein..."
              style={{ width: 210 }}
            />
            <button type="submit" className="btn btn-primary">Filter</button>
            {(compoundFilter || proteinFilter) && (
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => {
                  setCompoundFilter("");
                  setProteinFilter("");
                  load("", "");
                }}
              >
                Reset
              </button>
            )}
          </form>

          {chartData.length > 0 && (
            <div className="card" style={{ marginBottom: 18 }}>
              <h3 className="card-title">Predicted Binding Energy Profile (kcal/mol — within-target comparison preferred)</h3>
              <div style={{ width: "100%", height: 280 }}>
                <ResponsiveContainer>
                  <BarChart data={chartData} margin={{ top: 10, right: 20, left: 10, bottom: 52 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="pair" angle={-32} textAnchor="end" interval={0} tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip
                      formatter={(value) => [`${Number(value).toFixed(2)} kcal/mol`, "Predicted Score"]}
                      labelFormatter={(_, payload) => payload?.[0]?.payload?.fullPair || ""}
                    />
                    <Bar dataKey="binding_energy" name="Predicted Binding Energy (kcal/mol)" fill="#0f766e" radius={[0, 0, 6, 6]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          <div className="card">
            <h3 className="card-title">Docking Records ({results.length})</h3>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Compound</th>
                    <th>Target Gene</th>
                    <th>PDB ID</th>
                    <th>Status</th>
                    <th>Software</th>
                    <th>Predicted Energy (kcal/mol)</th>
                    <th>Cluster RMSD (Å)</th>
                    <th>Est. Ki</th>
                    <th>Hydrogen Bonds</th>
                    <th>Interaction Details</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((r) => {
                    const stKey = (r.status || "completed").toLowerCase();
                    const badge = STATUS_BADGE[stKey] || STATUS_BADGE.completed;
                    return (
                      <tr key={r.id}>
                        <td><strong>{r.compound_name}</strong></td>
                        <td><span className="badge badge-navy">{r.target_gene}</span></td>
                        <td className="mono">{r.pdb_id || "-"}</td>
                        <td><span className={badge.cls}>{badge.label}</span></td>
                        <td>{r.docking_software}</td>
                        <td><strong>{r.binding_energy !== null ? r.binding_energy.toFixed(2) : "-"}</strong></td>
                        <td>{r.rmsd !== null ? r.rmsd.toFixed(2) : "-"}</td>
                        <td className="mono">{r.inhibition_constant_ki || "-"}</td>
                        <td style={{ maxWidth: 230, fontSize: 12.5 }}>{r.hydrogen_bonds || "-"}</td>
                        <td style={{ maxWidth: 300, fontSize: 12.5 }}>{r.interaction_details || r.interacting_residues || "-"}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
