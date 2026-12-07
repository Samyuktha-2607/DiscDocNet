import React, { useEffect, useState } from "react";
import { Search, FlaskConical } from "lucide-react";
import { fetchCompounds } from "../services/api";
import DatasetUploadPanel from "../components/DatasetUploadPanel";
import ModuleHeader from "../components/ModuleHeader";

function formatExperimentalActivity(target) {
  const hasVal = target.activity_value !== null && target.activity_value !== undefined;
  if (target.activity_type && hasVal) {
    return `${target.activity_type} = ${target.activity_value}${target.activity_units ? ` ${target.activity_units}` : ""}`;
  }
  if (target.activity_type) {
    return target.activity_type;
  }
  return "-";
}

export default function CompoundsPage({ onBackDashboard, onOpenWorkspace }) {
  const [compounds, setCompounds] = useState([]);
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState(null);
  const [error, setError] = useState("");

  async function load(q = query) {
    try {
      const data = await fetchCompounds(q);
      setCompounds(data);
      if (data.length > 0 && (!selected || !data.some((c) => c.id === selected.id))) {
        setSelected(data[0]);
      } else if (selected) {
        const updated = data.find((c) => c.id === selected.id);
        if (updated) setSelected(updated);
      }
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    load("");
  }, []);

  function handleSearch(e) {
    e.preventDefault();
    load(query);
  }

  return (
    <div>
      <ModuleHeader
        badge="5 Reference Ligands"
        title="Nutraceutical Compound Explorer"
        subtitle="Bioactive compounds evaluated in IVDD: Curcumin, Quercetin, Resveratrol, Melatonin, and Baicalein. 2D structures are rendered directly from verified local SDF files."
        guideText="Compare chemical structures, Lipinski/ADME properties (molecular weight, LogP, TPSA, H-bond donors/acceptors, rotatable bonds), and PubChem/InChIKey identifiers before inspecting their docking behavior."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      <details className="upload-drawer">
        <summary>Dataset Import / Management (Compound-Target Associations)</summary>
        <div className="upload-drawer-body">
          <DatasetUploadPanel
            datasetType="compound_targets"
            title="Import Compound-Target Associations (Optional CSV / TSV)"
            acceptedFormats=".csv,.tsv,.txt"
            defaultSource="ChEMBL / BindingDB / STITCH"
            defaultReplaceMode="replace_uploaded"
            allowScopedReplace
            schemaHint="Required: compound_name, gene_symbol. Optional: interaction_type, confidence_score, evidence_source, activity_type (IC50/Ki/Kd/EC50), activity_value, activity_units (nM/uM), assay_id, pmid, source_record_id."
            hasData={compounds.some((c) => (c.associated_targets || []).length > 0)}
            onUploaded={() => load(query)}
          />
        </div>
      </details>

      <form onSubmit={handleSearch} className="toolbar">
        <div className="topbar-search" style={{ maxWidth: 380 }}>
          <Search size={16} color="#64748b" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search compound name, PubChem CID, formula, or SMILES..."
          />
        </div>
        <button type="submit" className="btn btn-primary">Search</button>
        {query && (
          <button
            type="button"
            className="btn btn-outline"
            onClick={() => {
              setQuery("");
              load("");
            }}
          >
            Reset
          </button>
        )}
      </form>

      {error && <div className="notice notice-error">{error}</div>}

      <div className="grid-3" style={{ marginBottom: 20 }}>
        {compounds.map((c) => {
          const isSelected = selected?.id === c.id;
          return (
            <div
              key={c.id}
              className="card"
              onClick={() => setSelected(c)}
              style={{
                cursor: "pointer",
                borderColor: isSelected ? "var(--teal-600)" : "var(--border)",
                boxShadow: isSelected ? "0 0 0 2px rgba(13, 148, 136, 0.2)" : undefined,
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                <strong style={{ fontSize: 16, color: "var(--navy-900)" }}>{c.name}</strong>
                <span className="badge badge-navy">CID: {c.pubchem_cid || "N/A"}</span>
              </div>

              <div
                className="compound-svg-box"
                dangerouslySetInnerHTML={{
                  __html: c.structure_svg || "<span style='color:#94a3b8;font-size:12px'>Structure preview unavailable</span>",
                }}
              />

              <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 8 }}>
                <span className="badge badge-teal">{c.molecular_formula}</span>
                <span className="badge badge-navy">{c.molecular_weight} g/mol</span>
                <span className="badge badge-amber">
                  {(c.associated_targets || []).length} imported target(s)
                </span>
              </div>
              <div className="mono" style={{ color: "var(--text-secondary)", wordBreak: "break-all" }}>
                SMILES: {c.smiles}
              </div>
            </div>
          );
        })}
      </div>

      {selected && (
        <div className="card">
          <h3 className="card-title"><FlaskConical size={17} /> Selected Compound Details — {selected.name}</h3>
          <div className="grid-2">
            <div>
              <p style={{ fontSize: 13.8, color: "var(--text-secondary)", marginTop: 0 }}>{selected.description}</p>
              <div className="table-wrap">
                <table>
                  <tbody>
                    <tr><th>PubChem CID</th><td className="mono">{selected.pubchem_cid}</td></tr>
                    <tr><th>Molecular Formula</th><td className="mono">{selected.molecular_formula}</td></tr>
                    <tr><th>Molecular Weight</th><td>{selected.molecular_weight} g/mol</td></tr>
                    <tr><th>InChIKey</th><td className="mono">{selected.inchi_key || "N/A"}</td></tr>
                    <tr><th>Canonical SMILES</th><td className="mono" style={{ wordBreak: "break-all" }}>{selected.smiles}</td></tr>
                    <tr><th>SDF Source File</th><td className="mono">{selected.sdf_filename || "N/A"}</td></tr>
                  </tbody>
                </table>
              </div>
            </div>

            <div>
              <h4 style={{ margin: "0 0 10px", color: "var(--navy-900)", fontSize: 14 }}>
                Physicochemical Properties (Lipinski / ADME Reference)
              </h4>
              <div className="table-wrap" style={{ marginBottom: 0 }}>
                <table>
                  <tbody>
                    <tr><th>XLogP / LogP</th><td>{selected.logp ?? "N/A"}</td></tr>
                    <tr><th>H-Bond Donors (HBD)</th><td>{selected.hbd ?? "N/A"}</td></tr>
                    <tr><th>H-Bond Acceptors (HBA)</th><td>{selected.hba ?? "N/A"}</td></tr>
                    <tr><th>TPSA</th><td>{selected.tpsa ? `${selected.tpsa} Å²` : "N/A"}</td></tr>
                    <tr><th>Rotatable Bonds</th><td>{selected.rotatable_bonds ?? "N/A"}</td></tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div style={{ marginTop: 22, paddingTop: 18, borderTop: "1px solid var(--border)" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 10, flexWrap: "wrap", marginBottom: 10 }}>
              <h4 style={{ margin: 0, color: "var(--navy-900)", fontSize: 15 }}>
                Associated Target Proteins ({(selected.associated_targets || []).length})
              </h4>
              <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
                Experimental activity (IC50 / Ki / Kd / EC50) is reported separately from confidence scores. Missing values are shown as &ldquo;-&rdquo;.
              </span>
            </div>

            {(selected.associated_targets || []).length === 0 ? (
              <div className="notice notice-pending" style={{ marginBottom: 0 }}>
                No compound-target interactions imported yet for {selected.name}. Import a verified compound-target CSV/TSV dataset above to populate this table.
              </div>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Gene Symbol</th>
                      <th>Interaction Type</th>
                      <th>Experimental Activity</th>
                      <th>Confidence Score</th>
                      <th>Evidence Source &amp; Provenance</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selected.associated_targets.map((t) => {
                      const activityDisplay = formatExperimentalActivity(t);
                      const cleanPmid = t.pmid ? String(t.pmid).trim() : "";
                      const isNumericPmid = /^\d+$/.test(cleanPmid);
                      return (
                        <tr key={t.id}>
                          <td><strong>{t.gene_symbol}</strong></td>
                          <td>{t.interaction_type || "-"}</td>
                          <td>
                            {activityDisplay === "-" ? (
                              <span style={{ color: "var(--text-muted)" }}>-</span>
                            ) : (
                              <span className="activity-pill">{activityDisplay}</span>
                            )}
                          </td>
                          <td className="mono">
                            {t.confidence_score !== null && t.confidence_score !== undefined ? t.confidence_score : "-"}
                          </td>
                          <td>
                            <div style={{ fontWeight: 600, color: "var(--navy-900)" }}>
                              {t.evidence_source || "-"}
                            </div>
                            <div className="provenance-meta">
                              <span className="provenance-item">
                                Assay ID: <span className="mono">{t.assay_id || "-"}</span>
                              </span>
                              <span className="provenance-item">
                                PMID:{" "}
                                {isNumericPmid ? (
                                  <a
                                    href={`https://pubmed.ncbi.nlm.nih.gov/${cleanPmid}/`}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="mono"
                                  >
                                    {cleanPmid}
                                  </a>
                                ) : (
                                  <span className="mono">{cleanPmid || "-"}</span>
                                )}
                              </span>
                              <span className="provenance-item">
                                Source Record ID: <span className="mono">{t.source_record_id || "-"}</span>
                              </span>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
