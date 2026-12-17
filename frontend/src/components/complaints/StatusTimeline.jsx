import React from "react";
import { CheckCircle2, Clock } from "lucide-react";
import { formatStatusLabel } from "../../constants/statuses";

export function StatusTimeline({ history = [] }) {
  if (!history.length) {
    return <p className="text-sm text-slate-500">No status history recorded yet.</p>;
  }

  return (
    <ol className="relative border-l border-slate-200 pl-5 space-y-5">
      {history.map((item, index) => {
        const isLatest = index === history.length - 1;
        return (
          <li key={item.id || index} className="relative">
            <span
              className={`absolute -left-[27px] flex h-5 w-5 items-center justify-center rounded-full border ${
                isLatest
                  ? "border-civic-navy bg-civic-navy text-white"
                  : "border-emerald-300 bg-emerald-50 text-civic-sage"
              }`}
            >
              {isLatest ? <Clock className="h-3 w-3" /> : <CheckCircle2 className="h-3 w-3" />}
            </span>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="text-sm font-semibold text-slate-900">
                {formatStatusLabel(item.to_status)}
                {item.from_status && (
                  <span className="ml-2 text-xs font-normal text-slate-500">
                    (from {formatStatusLabel(item.from_status)})
                  </span>
                )}
              </p>
              <time className="text-xs text-slate-500">
                {new Date(item.created_at).toLocaleString()}
              </time>
            </div>
            {item.notes && <p className="mt-1 text-xs text-slate-600">{item.notes}</p>}
            {item.changed_by_name && (
              <p className="mt-0.5 text-[11px] text-slate-400">Updated by {item.changed_by_name}</p>
            )}
          </li>
        );
      })}
    </ol>
  );
}
