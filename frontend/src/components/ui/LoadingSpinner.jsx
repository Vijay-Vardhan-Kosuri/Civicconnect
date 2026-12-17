import React from "react";

export function LoadingSpinner({ label = "Loading..." }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-slate-500" role="status">
      <div className="h-8 w-8 animate-spin rounded-full border-4 border-slate-200 border-t-civic-navy" />
      <p className="mt-3 text-sm">{label}</p>
    </div>
  );
}
