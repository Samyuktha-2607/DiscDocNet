/**
 * DiscDockNet REST API client.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

async function handleResponse(res) {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      if (data && data.detail) {
        message = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      }
    } catch {
      // Fallback to status text
      message = res.statusText || message;
    }
    throw new Error(message);
  }
  return res.json();
}

export async function fetchDashboard() {
  const res = await fetch(`${API_BASE}/dashboard`);
  return handleResponse(res);
}

export async function fetchCompounds(query = "") {
  const url = query
    ? `${API_BASE}/compounds/search?q=${encodeURIComponent(query)}`
    : `${API_BASE}/compounds`;
  const res = await fetch(url);
  return handleResponse(res);
}

export async function fetchProteins(query = "", category = "") {
  if (query) {
    const res = await fetch(`${API_BASE}/proteins/search?q=${encodeURIComponent(query)}`);
    return handleResponse(res);
  }
  const url = category
    ? `${API_BASE}/proteins?category=${encodeURIComponent(category)}`
    : `${API_BASE}/proteins`;
  const res = await fetch(url);
  return handleResponse(res);
}

export async function fetchDocking(compound = "", protein = "") {
  const params = new URLSearchParams();
  if (compound) params.set("compound", compound);
  if (protein) params.set("protein", protein);
  const qs = params.toString();
  const res = await fetch(`${API_BASE}/docking${qs ? `?${qs}` : ""}`);
  return handleResponse(res);
}

export async function fetchPPINetwork(minScore = null) {
  const qs = minScore !== null && minScore !== "" ? `?min_score=${encodeURIComponent(minScore)}` : "";
  const res = await fetch(`${API_BASE}/ppi${qs}`);
  return handleResponse(res);
}

export async function fetchHubGenes(algorithm = "") {
  const qs = algorithm ? `?algorithm=${encodeURIComponent(algorithm)}` : "";
  const res = await fetch(`${API_BASE}/hub-genes${qs}`);
  return handleResponse(res);
}

export async function fetchGOResults(category = "") {
  const qs = category ? `?category=${encodeURIComponent(category)}` : "";
  const res = await fetch(`${API_BASE}/go${qs}`);
  return handleResponse(res);
}

export async function fetchKEGGResults(significantOnly = false) {
  const qs = significantOnly ? "?significant_only=true" : "";
  const res = await fetch(`${API_BASE}/kegg${qs}`);
  return handleResponse(res);
}

export async function runGlobalSearch(query) {
  const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}`);
  return handleResponse(res);
}

export async function fetchDatasetUploads() {
  const res = await fetch(`${API_BASE}/datasets/uploads`);
  return handleResponse(res);
}

export async function uploadDataset(datasetType, file, source, replaceMode = "replace", notes = "") {
  const form = new FormData();
  form.append("file", file);
  form.append("source", source || "User Upload");
  form.append("replace_mode", replaceMode);
  if (notes) form.append("notes", notes);

  const res = await fetch(`${API_BASE}/datasets/upload/${encodeURIComponent(datasetType)}`, {
    method: "POST",
    body: form,
  });
  return handleResponse(res);
}

export async function clearDataset(datasetType) {
  const res = await fetch(`${API_BASE}/datasets/${encodeURIComponent(datasetType)}`, {
    method: "DELETE",
  });
  return handleResponse(res);
}

export function getCsvExportUrl(section) {
  return `${API_BASE}/reports/csv/${encodeURIComponent(section)}`;
}

export function getPdfExportUrl() {
  return `${API_BASE}/reports/pdf`;
}


export async function fetchAssistantStatus() {
  const res = await fetch(`${API_BASE}/assistant/status`);
  return handleResponse(res);
}

export async function sendAssistantMessage(message, history = []) {
  const res = await fetch(`${API_BASE}/assistant/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, history }),
  });
  return handleResponse(res);
}
