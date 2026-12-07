import React, { useState } from "react";
import { Upload, CheckCircle2, AlertCircle, Trash2 } from "lucide-react";
import { uploadDataset, clearDataset } from "../services/api";

export default function DatasetUploadPanel({
  datasetType,
  title,
  acceptedFormats = ".csv,.tsv,.txt",
  schemaHint,
  extraGuide = null,
  defaultSource = "User Upload",
  defaultReplaceMode = "replace",
  allowScopedReplace = false,
  canClear = true,
  hasData = false,
  onUploaded,
}) {
  const [file, setFile] = useState(null);
  const [source, setSource] = useState(defaultSource);
  const [replaceMode, setReplaceMode] = useState(defaultReplaceMode);
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [warnings, setWarnings] = useState([]);

  async function handleUpload(e) {
    e.preventDefault();
    if (!file) {
      setError("Please select a CSV/TSV/JSON file to upload.");
      return;
    }
    setLoading(true);
    setError("");
    setSuccess("");
    setWarnings([]);
    try {
      const resp = await uploadDataset(datasetType, file, source, replaceMode, notes);
      setSuccess(resp.message);
      setWarnings(Array.isArray(resp.warnings) ? resp.warnings : []);
      setFile(null);
      e.target.reset();
      if (onUploaded) await onUploaded(resp);
    } catch (err) {
      setError(err.message || "Dataset import failed.");
    } finally {
      setLoading(false);
    }
  }

  async function handleClear() {
    setLoading(true);
    setError("");
    setSuccess("");
    setWarnings([]);
    try {
      const resp = await clearDataset(datasetType);
      setSuccess(resp.message);
      if (onUploaded) await onUploaded(resp);
    } catch (err) {
      setError(err.message || "Failed to clear dataset.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="upload-box">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, marginBottom: 10, flexWrap: "wrap" }}>
        <div>
          <strong style={{ color: "var(--navy-900)", fontSize: 14 }}>{title}</strong>
          {schemaHint && (
            <div style={{ fontSize: 12, color: "var(--text-secondary)", marginTop: 3 }}>{schemaHint}</div>
          )}
        </div>
        {canClear && hasData && (
          <button type="button" className="btn btn-danger" onClick={handleClear} disabled={loading}>
            <Trash2 size={14} /> Reset to Pending
          </button>
        )}
      </div>

      {extraGuide && <div style={{ marginBottom: 12 }}>{extraGuide}</div>}

      <form onSubmit={handleUpload} className="toolbar" style={{ marginBottom: 0 }}>
        <input
          type="file"
          accept={acceptedFormats}
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="input"
          style={{ flex: "1 1 220px" }}
        />
        <input
          type="text"
          value={source}
          onChange={(e) => setSource(e.target.value)}
          placeholder="Data source (e.g. AutoDock 4.2.6)"
          className="input"
          style={{ width: 200 }}
        />
        <select
          value={replaceMode}
          onChange={(e) => setReplaceMode(e.target.value)}
          className="select"
        >
          {allowScopedReplace ? (
            <>
              <option value="replace_uploaded">Replace uploaded compounds only</option>
              <option value="append">Append (skip exact duplicates)</option>
              <option value="replace">Replace all compounds (global)</option>
            </>
          ) : (
            <>
              <option value="replace">Replace existing</option>
              <option value="append">Append rows</option>
            </>
          )}
        </select>
        <input
          type="text"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Optional notes"
          className="input"
          style={{ width: 170 }}
        />
        <button type="submit" className="btn btn-teal" disabled={loading}>
          <Upload size={15} /> {loading ? "Importing..." : "Import Dataset"}
        </button>
      </form>

      {error && (
        <div className="notice notice-error" style={{ marginTop: 12, marginBottom: 0 }}>
          <AlertCircle size={17} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>{error}</div>
        </div>
      )}
      {success && (
        <div className="notice notice-success" style={{ marginTop: 12, marginBottom: 0 }}>
          <CheckCircle2 size={17} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <div>{success}</div>
            {warnings.length > 0 && (
              <ul style={{ margin: "6px 0 0 18px", padding: 0, fontSize: 12.5 }}>
                {warnings.map((w, idx) => (
                  <li key={idx}>{w}</li>
                ))}
              </ul>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
