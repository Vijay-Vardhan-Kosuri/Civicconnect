import React, { useEffect, useState } from "react";
import { auditService } from "../services/auditService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Pagination } from "../components/ui/Pagination";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function AuditLogsPage() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({ count: 0, total_pages: 1 });
  const [actionFilter, setActionFilter] = useState("");

  useEffect(() => {
    setLoading(true);
    const params = { page };
    if (actionFilter) params.action = actionFilter;
    auditService
      .list(params)
      .then((res) => {
        setLogs(res.results || []);
        setMeta({ count: res.count || 0, total_pages: res.total_pages || 1 });
      })
      .finally(() => setLoading(false));
  }, [page, actionFilter]);

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "Audit Logs" }]} />
      <Card
        title="System Audit Trail"
        subtitle="Immutable security and administrative event log (Super Admin only)."
        actions={
          <select
            value={actionFilter}
            onChange={(e) => {
              setPage(1);
              setActionFilter(e.target.value);
            }}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs"
          >
            <option value="">All Actions</option>
            <option value="LOGIN_SUCCESS">Login Success</option>
            <option value="LOGIN_FAILED">Login Failed</option>
            <option value="COMPLAINT_CREATED">Complaint Created</option>
            <option value="STATUS_TRANSITION">Status Transition</option>
            <option value="COMPLAINT_ASSIGNED">Complaint Assigned</option>
            <option value="ESCALATION_TRIGGERED">Escalation Triggered</option>
            <option value="ADMIN_ACTION">Admin Action</option>
          </select>
        }
      >
        {loading ? (
          <LoadingSpinner />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 uppercase text-slate-500">
                    <th className="py-2 pr-3">Timestamp</th>
                    <th className="py-2 pr-3">Actor</th>
                    <th className="py-2 pr-3">Action</th>
                    <th className="py-2 pr-3">Entity</th>
                    <th className="py-2 pr-3">Description</th>
                    <th className="py-2">IP</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {logs.map((l) => (
                    <tr key={l.id}>
                      <td className="py-2 pr-3 text-slate-500">
                        {new Date(l.created_at).toLocaleString()}
                      </td>
                      <td className="py-2 pr-3 font-medium text-slate-800">
                        {l.user_email || "System"}
                      </td>
                      <td className="py-2 pr-3 font-mono font-semibold text-civic-navy">
                        {l.action}
                      </td>
                      <td className="py-2 pr-3 text-slate-600">
                        {l.entity_type}:{l.entity_id}
                      </td>
                      <td className="py-2 pr-3 text-slate-700">{l.description}</td>
                      <td className="py-2 font-mono text-slate-400">{l.ip_address || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <Pagination
              currentPage={page}
              totalPages={meta.total_pages}
              totalCount={meta.count}
              onPageChange={setPage}
            />
          </>
        )}
      </Card>
    </div>
  );
}
