export const COMPLAINT_STATUSES = [
  "SUBMITTED",
  "ACKNOWLEDGED",
  "UNDER_VERIFICATION",
  "VERIFIED",
  "ASSIGNED",
  "UNDER_INVESTIGATION",
  "IN_PROGRESS",
  "ON_HOLD",
  "RESOLUTION_SUBMITTED",
  "RESOLVED",
  "CLOSED",
  "REJECTED",
  "REOPENED",
  "ESCALATED",
];

export const STATUS_LABELS = {
  SUBMITTED: "Submitted",
  ACKNOWLEDGED: "Acknowledged",
  UNDER_VERIFICATION: "Under Verification",
  VERIFIED: "Verified",
  ASSIGNED: "Assigned",
  UNDER_INVESTIGATION: "Under Investigation",
  IN_PROGRESS: "In Progress",
  ON_HOLD: "On Hold",
  RESOLUTION_SUBMITTED: "Resolution Submitted",
  RESOLVED: "Resolved",
  CLOSED: "Closed",
  REJECTED: "Rejected",
  REOPENED: "Reopened",
  ESCALATED: "Escalated",
};

export const STATUS_COLORS = {
  SUBMITTED: "bg-slate-100 text-slate-800 border-slate-300",
  ACKNOWLEDGED: "bg-sky-50 text-sky-800 border-sky-200",
  UNDER_VERIFICATION: "bg-indigo-50 text-indigo-800 border-indigo-200",
  VERIFIED: "bg-teal-50 text-teal-800 border-teal-200",
  ASSIGNED: "bg-cyan-50 text-cyan-800 border-cyan-200",
  UNDER_INVESTIGATION: "bg-amber-50 text-amber-800 border-amber-200",
  IN_PROGRESS: "bg-blue-50 text-blue-800 border-blue-200",
  ON_HOLD: "bg-orange-50 text-orange-800 border-orange-200",
  RESOLUTION_SUBMITTED: "bg-purple-50 text-purple-800 border-purple-200",
  RESOLVED: "bg-emerald-50 text-emerald-800 border-emerald-200",
  CLOSED: "bg-slate-200 text-slate-700 border-slate-300",
  REJECTED: "bg-red-50 text-red-800 border-red-200",
  REOPENED: "bg-amber-100 text-amber-900 border-amber-300",
  ESCALATED: "bg-rose-100 text-rose-900 border-rose-300",
};

export const PRIORITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"];

export const PRIORITY_COLORS = {
  LOW: "bg-slate-100 text-slate-700 border-slate-200",
  MEDIUM: "bg-sky-50 text-sky-700 border-sky-200",
  HIGH: "bg-amber-50 text-amber-800 border-amber-200",
  CRITICAL: "bg-red-100 text-red-900 border-red-300",
};

export function formatStatusLabel(status) {
  return STATUS_LABELS[status] || status?.replace(/_/g, " ") || "";
}
