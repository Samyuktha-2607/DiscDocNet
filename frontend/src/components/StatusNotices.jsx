import React from "react";
import { Clock, Info } from "lucide-react";

export function PendingNotice({ title, message }) {
  return (
    <div className="notice notice-pending">
      <Clock size={18} style={{ flexShrink: 0, marginTop: 2 }} />
      <div>
        {title && <strong style={{ display: "block", marginBottom: 2 }}>{title}</strong>}
        <span>{message}</span>
      </div>
    </div>
  );
}

export function IntegrityNotice({ message }) {
  return (
    <div className="notice notice-info">
      <Info size={18} style={{ flexShrink: 0, marginTop: 2 }} />
      <div>{message}</div>
    </div>
  );
}
