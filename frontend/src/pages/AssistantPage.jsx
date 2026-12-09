import React, { useEffect, useRef, useState } from "react";
import {
  AlertTriangle,
  Bot,
  Calculator,
  CheckCircle2,
  Database,
  Info,
  Send,
  Sparkles,
  Trash2,
  User,
} from "lucide-react";
import ModuleHeader from "../components/ModuleHeader";
import { fetchAssistantStatus, sendAssistantMessage } from "../services/api";

const FORMULA_SUGGESTIONS = [
  "Calculate Ki if docking energy is -10.59 kcal/mol",
  "Calculate network density for 14 nodes and 69 edges",
  "Explain how the enrichment p-value is calculated",
  "Show an example of Benjamini–Hochberg correction",
];

const FALLBACK_SUGGESTIONS = [
  "What is DiscDockNet?",
  "What is intervertebral disc degeneration?",
  "Which compound had the best docking score against MMP13?",
  "Explain our PPI network.",
  "What are hub genes?",
  "What does GO enrichment tell us?",
  "Explain the difference between docking and experimental binding.",
  "What are the limitations of our research?",
];

function createWelcomeMessage(statusData) {
  const scopeNote = statusData
    ? `I have live access to your current project workspace (**${statusData.dataset_counts?.compounds ?? 5} nutraceutical compounds**, **${statusData.dataset_counts?.proteins ?? 14} IVDD protein targets**, docking predictions, curated ChEMBL/PubMed records, PPI topology, hub genes, and GO/KEGG pathways).`
    : "I am connected to the DiscDockNet project workspace.";

  return {
    id: "welcome",
    role: "assistant",
    content:
      `Hi! I'm your **DiscDockNet Research Assistant**. Think of me as a scientific tutor who can help explain concepts in plain English and walk through what our analysis results actually mean.\n\n` +
      `${scopeNote}\n\n` +
      `Pick a suggested question on the left or ask anything in your own words—including follow-ups like *"Why did we use AutoDock?"* or *"What does -10.59 mean?"*.`,
    mode: statusData?.configured ? "llm" : "db_fallback_unconfigured",
    sources: [],
    error: null,
    isWelcome: true,
  };
}

function cleanLatexForDisplay(raw) {
  let out = String(raw || "");
  out = out.replace(/\$\$([\s\S]*?)\$\$/g, (_, inner) => cleanLatexExpr(inner));
  out = out.replace(/\$([^$\n]+?)\$/g, (_, inner) => cleanLatexExpr(inner));
  return out;
}

function cleanLatexExpr(expr) {
  let s = String(expr || "");
  s = s.replace(/\\text\{([^}]*)\}/g, "$1");
  s = s.replace(/\\mathrm\{([^}]*)\}/g, "$1");
  s = s.replace(/\\Delta/g, "Δ");
  s = s.replace(/\\mu/g, "µ");
  s = s.replace(/\\alpha/g, "α");
  s = s.replace(/\\sigma/g, "σ");
  s = s.replace(/\\Sigma/g, "Σ");
  s = s.replace(/\\cdot/g, "·");
  s = s.replace(/\\times/g, "×");
  s = s.replace(/\\approx/g, "≈");
  s = s.replace(/\\le/g, "≤");
  s = s.replace(/\\ge/g, "≥");
  s = s.replace(/\\neq/g, "≠");
  s = s.replace(/\\(ln|exp|log)\b/g, "$1");
  s = s.replace(/\\\s+/g, " ");
  s = s.replace(/\{([^}]*)\}/g, "$1");
  s = s.replace(/_([A-Za-z0-9]+)/g, "$1");
  return s.trim();
}

function renderInlineSegments(text) {
  const normalized = cleanLatexForDisplay(text);
  const tokens = normalized.split(/(\*\*[^*]+\*\*|\*[^*\n]+\*|`[^`]+`)/g);
  return tokens.map((tok, idx) => {
    if (tok.startsWith("**") && tok.endsWith("**") && tok.length > 4) {
      return (
        <strong key={idx} className="assistant-bold-term">
          {tok.slice(2, -2)}
        </strong>
      );
    }
    if (
      tok.startsWith("*") &&
      tok.endsWith("*") &&
      !tok.startsWith("**") &&
      tok.length > 2
    ) {
      return <em key={idx}>{tok.slice(1, -1)}</em>;
    }
    if (tok.startsWith("`") && tok.endsWith("`") && tok.length > 2) {
      return (
        <code key={idx} className="assistant-inline-code">
          {tok.slice(1, -1)}
        </code>
      );
    }
    return <React.Fragment key={idx}>{tok}</React.Fragment>;
  });
}

function FormattedMessage({ text }) {
  const lines = String(text || "").split("\n");
  const blocks = [];
  let listType = null; // "ul" | "ol" | null
  let listBuffer = [];

  const flushList = (keyPrefix) => {
    if (!listBuffer.length) return;
    if (listType === "ol") {
      blocks.push(
        <ol key={`${keyPrefix}-ol`} className="assistant-msg-list assistant-msg-ol">
          {listBuffer.map((item, idx) => (
            <li key={idx}>{renderInlineSegments(item)}</li>
          ))}
        </ol>
      );
    } else {
      blocks.push(
        <ul key={`${keyPrefix}-ul`} className="assistant-msg-list">
          {listBuffer.map((item, idx) => (
            <li key={idx}>{renderInlineSegments(item)}</li>
          ))}
        </ul>
      );
    }
    listType = null;
    listBuffer = [];
  };

  lines.forEach((rawLine, idx) => {
    const trimmed = rawLine.trim();

    if (!trimmed) {
      flushList(`blank-${idx}`);
      return;
    }

    const headingMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (headingMatch) {
      flushList(`h-${idx}`);
      const level = headingMatch[1].length;
      blocks.push(
        <h4
          key={`hd-${idx}`}
          className={level <= 2 ? "assistant-msg-heading" : "assistant-msg-subheading"}
        >
          {renderInlineSegments(headingMatch[2])}
        </h4>
      );
      return;
    }

    const ulMatch = trimmed.match(/^[-*\u2022]\s+(.+)$/);
    if (ulMatch) {
      if (listType && listType !== "ul") flushList(`sw-ul-${idx}`);
      listType = "ul";
      listBuffer.push(ulMatch[1]);
      return;
    }

    const olMatch = trimmed.match(/^\d+\.\s+(.+)$/);
    if (olMatch) {
      if (listType && listType !== "ol") flushList(`sw-ol-${idx}`);
      listType = "ol";
      listBuffer.push(olMatch[1]);
      return;
    }

    flushList(`p-${idx}`);
    blocks.push(
      <p key={`p-${idx}`} className="assistant-msg-p">
        {renderInlineSegments(trimmed)}
      </p>
    );
  });

  flushList("end");

  return <div className="assistant-msg-body">{blocks}</div>;
}

export default function AssistantPage({ onBackDashboard, onOpenWorkspace }) {
  const [statusData, setStatusData] = useState(null);
  const [statusError, setStatusError] = useState("");
  const [messages, setMessages] = useState(() => [createWelcomeMessage(null)]);
  const [inputValue, setInputValue] = useState("");
  const [loading, setLoading] = useState(false);
  const [requestError, setRequestError] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    let active = true;
    fetchAssistantStatus()
      .then((data) => {
        if (!active) return;
        setStatusData(data);
        setMessages((prev) => {
          if (prev.length === 1 && prev[0].isWelcome) {
            return [createWelcomeMessage(data)];
          }
          return prev;
        });
      })
      .catch((err) => {
        if (!active) return;
        setStatusError(err.message || "Failed to load assistant status.");
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, loading]);

  const suggestions = statusData?.suggested_questions?.length
    ? statusData.suggested_questions
    : FALLBACK_SUGGESTIONS;

  async function submitQuestion(rawQuestion) {
    const question = (rawQuestion ?? inputValue).trim();
    if (!question || loading) return;

    const historyPayload = messages
      .filter((m) => !m.isWelcome)
      .slice(-8)
      .map((m) => ({ role: m.role, content: m.content }));

    const userMsg = {
      id: `user-${Date.now()}`,
      role: "user",
      content: question,
    };

    setRequestError("");
    setInputValue("");
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const resp = await sendAssistantMessage(question, historyPayload);
      const assistantMsg = {
        id: `asst-${Date.now()}`,
        role: "assistant",
        content: resp.answer,
        mode: resp.mode,
        provider: resp.provider,
        model: resp.model,
        configured: resp.configured,
        error: resp.error,
        sources: resp.sources || [],
        disclaimer: resp.disclaimer,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setRequestError(err.message || "Failed to contact DiscDockNet Research Assistant API.");
    } finally {
      setLoading(false);
    }
  }

  function handleClearConversation() {
    setRequestError("");
    setMessages([createWelcomeMessage(statusData)]);
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submitQuestion();
    }
  }

  return (
    <div>
      <ModuleHeader
        badge="AI Research Tutor"
        title="DiscDockNet Research Assistant"
        subtitle="Conversational scientific explanations grounded in live DiscDockNet SQLite results—designed to help you understand biological meaning, methods, and caveats."
        guideText="Explains concepts and project findings in plain language while keeping computational docking separate from experimental assays and clinical claims."
        onBackDashboard={onBackDashboard}
        onOpenWorkspace={onOpenWorkspace}
      />

      {statusError && (
        <div className="notice notice-error" style={{ marginBottom: 16 }}>
          Unable to check assistant backend status: {statusError}
        </div>
      )}

      {statusData && (
        <div
          className={`notice ${statusData.configured ? "notice-info" : "notice-warning"} assistant-status-bar`}
          style={{ marginBottom: 18 }}
        >
          <div className="assistant-status-main">
            {statusData.configured ? (
              <CheckCircle2 size={18} style={{ flexShrink: 0, marginTop: 2 }} />
            ) : (
              <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
            )}
            <div>
              <strong>
                {statusData.configured
                  ? `LLM Tutor Active: ${statusData.provider} (${statusData.model})`
                  : "LLM API Key Not Configured — Grounded Tutor Fallback Active"}
              </strong>
              <div style={{ marginTop: 3, fontSize: 13 }}>{statusData.status_message}</div>
            </div>
          </div>
          <div className="assistant-db-pills">
            <span className="badge badge-navy">
              {statusData.dataset_counts?.compounds ?? 0} Compounds
            </span>
            <span className="badge badge-teal">
              {statusData.dataset_counts?.proteins ?? 0} Targets
            </span>
            <span className="badge badge-navy">
              {statusData.dataset_counts?.docking_results ?? 0} Docking
            </span>
            <span className="badge badge-teal">
              {statusData.dataset_counts?.compound_targets ?? 0} Curated Links
            </span>
            <span className="badge badge-navy">
              {statusData.dataset_counts?.ppi_edges ?? 0} PPI Edges
            </span>
          </div>
        </div>
      )}

      <div className="assistant-layout">
        <aside className="assistant-side-col">
          <section className="card" style={{ marginBottom: 16 }}>
            <div className="assistant-side-heading">
              <Sparkles size={16} color="#0f766e" />
              <h3 className="card-title" style={{ margin: 0 }}>Suggested Questions</h3>
            </div>
            <p className="card-desc">
              Click any topic to explore concepts, interpret results, or check study limits.
            </p>
            <div className="assistant-suggestions-list">
              {suggestions.map((q) => (
                <button
                  key={q}
                  type="button"
                  className="assistant-suggestion-btn"
                  disabled={loading}
                  onClick={() => submitQuestion(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </section>

          <section className="card" style={{ marginBottom: 16 }}>
            <div className="assistant-side-heading">
              <Calculator size={16} color="#0f2942" />
              <h3 className="card-title" style={{ margin: 0 }}>Formulas &amp; Calculations</h3>
            </div>
            <p className="card-desc">
              Run Python-verified thermodynamic, network, enrichment, and statistical calculations step by step.
            </p>
            <div className="assistant-suggestions-list">
              {FORMULA_SUGGESTIONS.map((q) => (
                <button
                  key={q}
                  type="button"
                  className="assistant-suggestion-btn"
                  disabled={loading}
                  onClick={() => submitQuestion(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          </section>

          <section className="card">
            <div className="assistant-side-heading">
              <Info size={16} color="#0f2942" />
              <h3 className="card-title" style={{ margin: 0 }}>Scientific Reliability</h3>
            </div>
            <ul className="assistant-guardrail-list">
              <li>
                <strong>Docking vs. experiments:</strong> AutoDock 4.2.6 scores (kcal/mol) are computer predictions, not measured IC50, Ki, or Kd values.
              </li>
              <li>
                <strong>Evidence tiers kept clear:</strong> Biochemical activity and covalent binding are distinguished from functional or gene-expression findings.
              </li>
              <li>
                <strong>No treatment claims:</strong> Results generate target hypotheses rather than proving any compound treats or cures IVDD.
              </li>
              <li>
                <strong>Honest gaps:</strong> Unimported or missing data is stated openly.
              </li>
            </ul>
          </section>
        </aside>

        <section className="card assistant-chat-card" aria-label="Research Assistant Chat">
          <div className="assistant-chat-header">
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <div className="assistant-avatar-badge">
                <Bot size={18} />
              </div>
              <div>
                <h3 className="card-title" style={{ margin: 0 }}>Research Tutor Chat</h3>
                <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
                  Follow-up questions supported &bull; {messages.filter((m) => !m.isWelcome).length} message(s)
                </span>
              </div>
            </div>

            <button
              type="button"
              className="btn btn-outline btn-sm"
              onClick={handleClearConversation}
              disabled={loading || (messages.length === 1 && messages[0].isWelcome)}
            >
              <Trash2 size={14} /> Clear Conversation
            </button>
          </div>

          <div className="assistant-messages-scroll">
            {messages.map((msg) => {
              const isUser = msg.role === "user";
              return (
                <div
                  key={msg.id}
                  className={`assistant-msg-row ${isUser ? "user" : "assistant"}`}
                >
                  <div className={`assistant-bubble ${isUser ? "user" : "assistant"}`}>
                    <div className="assistant-bubble-meta">
                      <span className="assistant-role-tag">
                        {isUser ? <User size={13} /> : <Bot size={13} />}
                        {isUser ? "Researcher" : "DiscDockNet Assistant"}
                      </span>
                      {!isUser && !msg.isWelcome && (
                        <span
                          className={`badge ${
                            msg.mode === "llm" ? "badge-teal" : "badge-amber"
                          }`}
                          title={msg.error || undefined}
                        >
                          {msg.mode === "llm"
                            ? `${msg.provider} (${msg.model})`
                            : msg.mode === "db_fallback_error"
                            ? "Verified Local Fallback"
                            : "Grounded Tutor Fallback"}
                        </span>
                      )}
                    </div>

                    {!isUser && msg.mode === "db_fallback_error" && msg.error && (
                      <div className="assistant-inline-notice">
                        Gemini was temporarily unavailable ({msg.error.includes("503") ? "high demand / HTTP 503" : "API error"}) — showing verified DiscDockNet computation &amp; explanation directly.
                      </div>
                    )}

                    <FormattedMessage text={msg.content} />

                    {!isUser && msg.sources && msg.sources.length > 0 && (
                      <div className="assistant-sources-box">
                        <div className="assistant-sources-chips">
                          <span className="assistant-sources-label">
                            <Database size={11} /> Sources checked:
                          </span>
                          {msg.sources.map((src, idx) => (
                            <span
                              key={`${src.module}-${idx}`}
                              className="assistant-source-chip"
                              title={src.provenance}
                            >
                              {src.label}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}

            {loading && (
              <div className="assistant-msg-row assistant">
                <div className="assistant-bubble assistant assistant-loading-bubble">
                  <div className="assistant-bubble-meta">
                    <span className="assistant-role-tag">
                      <Bot size={13} /> DiscDockNet Assistant
                    </span>
                  </div>
                  <div className="assistant-typing">
                    <span className="assistant-dot" />
                    <span className="assistant-dot" />
                    <span className="assistant-dot" />
                    <span style={{ marginLeft: 6, fontSize: 13, color: "var(--text-secondary)" }}>
                      Thinking and checking DiscDockNet records...
                    </span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {requestError && (
            <div className="notice notice-error" style={{ marginTop: 10, marginBottom: 6 }}>
              {requestError}
            </div>
          )}

          <div className="assistant-quick-formulas" aria-label="Quick formula prompts">
            <span className="assistant-quick-label">
              <Calculator size={12} /> Try formula:
            </span>
            {FORMULA_SUGGESTIONS.map((q) => (
              <button
                key={`quick-${q}`}
                type="button"
                className="assistant-quick-chip"
                disabled={loading}
                onClick={() => submitQuestion(q)}
              >
                {q}
              </button>
            ))}
          </div>

          <form
            className="assistant-input-form"
            onSubmit={(e) => {
              e.preventDefault();
              submitQuestion();
            }}
          >
            <textarea
              className="assistant-textarea"
              rows={2}
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a question, formula, or calculation (e.g., Calculate Ki if docking energy is -10.59 kcal/mol)..."
              disabled={loading}
              aria-label="Ask the DiscDockNet Research Assistant"
            />
            <button
              type="submit"
              className="btn btn-primary assistant-send-btn"
              disabled={loading || !inputValue.trim()}
            >
              <Send size={15} />
              <span>{loading ? "Sending..." : "Send"}</span>
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
