import React from "react";
import {
  PRIORITY_COLORS,
  STATUS_COLORS,
  formatStatusLabel,
} from "../../constants/statuses";

export function StatusBadge({ status }) {
  const colorClass = STATUS_COLORS[status] || "bg-slate-100 text-slate-800 border-slate-200";
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${colorClass}`}
    >
      {formatStatusLabel(status)}
    </span>
  );
}

export function PriorityBadge({ priority }) {
  const colorClass = PRIORITY_COLORS[priority] || "bg-slate-100 text-slate-700 border-slate-200";
  return (
    <span
      className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-semibold ${colorClass}`}
    >
      {priority}
    </span>
  );
}
