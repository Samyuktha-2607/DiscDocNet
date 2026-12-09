import React from "react";
import { ArrowLeft, Database } from "lucide-react";

export default function ModuleHeader({
  badge,
  title,
  subtitle,
  guideText,
  onBackDashboard,
  onOpenWorkspace,
}) {
  return (
    <div className="module-header-wrap">
      <div className="module-breadcrumb-row">
        {onBackDashboard && (
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={onBackDashboard}
          >
            <ArrowLeft size={14} /> Back to Dashboard
          </button>
        )}
        {badge && <span className="badge badge-teal">{badge}</span>}
        {onOpenWorkspace && (
          <button
            type="button"
            className="btn btn-ghost btn-sm"
            onClick={onOpenWorkspace}
            style={{ marginLeft: "auto" }}
          >
            <Database size={14} /> Open Data Workspace
          </button>
        )}
      </div>

      <div className="page-header" style={{ marginBottom: guideText ? 12 : 18 }}>
        <h2 className="page-title">{title}</h2>
        <p className="page-subtitle">{subtitle}</p>
      </div>

      {guideText && (
        <div className="module-guide-card">
          <strong>What this analysis shows:</strong> {guideText}
        </div>
      )}
    </div>
  );
}
