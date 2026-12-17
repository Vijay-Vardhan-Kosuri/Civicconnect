import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FilePlus2, Search } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { ROLES } from "../constants/roles";
import { COMPLAINT_STATUSES, PRIORITIES, formatStatusLabel } from "../constants/statuses";
import { complaintService } from "../services/complaintService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { StatusBadge, PriorityBadge } from "../components/ui/Badge";
import { Pagination } from "../components/ui/Pagination";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { EmptyState } from "../components/ui/EmptyState";

export function ComplaintsListPage() {
  const { hasRole } = useAuth();
  const [complaints, setComplaints] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [meta, setMeta] = useState({ count: 0, total_pages: 1 });
  const [filters, setFilters] = useState({
    search: "",
    status: "",
    priority: "",
    category: "",
    ordering: "-created_at",
  });

  useEffect(() => {
    complaintService
      .categories()
      .then((res) => setCategories(res.results || res))
      .catch(() => {});
  }, []);

  const loadComplaints = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, ordering: filters.ordering };
      if (filters.search) params.search = filters.search;
      if (filters.status) params.status = filters.status;
      if (filters.priority) params.priority = filters.priority;
      if (filters.category) params.category = filters.category;

      const res = await complaintService.list(params);
      setComplaints(res.results || []);
      setMeta({ count: res.count || 0, total_pages: res.total_pages || 1 });
    } catch {
      setComplaints([]);
    } finally {
      setLoading(false);
    }
  }, [page, filters]);

  useEffect(() => {
    loadComplaints();
  }, [loadComplaints]);

  const handleFilterChange = (key, value) => {
    setPage(1);
    setFilters((prev) => ({ ...prev, [key]: value }));
  };

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "Complaints" }]} />

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Grievance Directory</h1>
          <p className="text-xs text-slate-500">Search, filter, and track municipal complaints.</p>
        </div>
        {hasRole(ROLES.CITIZEN) && (
          <Link to="/complaints/new">
            <Button>
              <FilePlus2 className="h-4 w-4" />
              New Grievance
            </Button>
          </Link>
        )}
      </div>

      <Card>
        <div className="mb-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={filters.search}
              onChange={(e) => handleFilterChange("search", e.target.value)}
              placeholder="Search ref#, title, location..."
              className="w-full rounded-md border border-slate-300 py-2 pl-9 pr-3 text-sm focus:border-civic-navy focus:outline-none"
            />
          </div>

          <select
            aria-label="Filter by status"
            value={filters.status}
            onChange={(e) => handleFilterChange("status", e.target.value)}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
          >
            <option value="">All Statuses</option>
            {COMPLAINT_STATUSES.map((s) => (
              <option key={s} value={s}>
                {formatStatusLabel(s)}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by priority"
            value={filters.priority}
            onChange={(e) => handleFilterChange("priority", e.target.value)}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
          >
            <option value="">All Priorities</option>
            {PRIORITIES.map((p) => (
              <option key={p} value={p}>
                {p}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by category"
            value={filters.category}
            onChange={(e) => handleFilterChange("category", e.target.value)}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>

          <select
            aria-label="Sort complaints"
            value={filters.ordering}
            onChange={(e) => handleFilterChange("ordering", e.target.value)}
            className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
          >
            <option value="-created_at">Newest First</option>
            <option value="created_at">Oldest First</option>
            <option value="expected_resolution_at">SLA Deadline</option>
            <option value="-priority">Priority</option>
          </select>
        </div>

        {loading ? (
          <LoadingSpinner />
        ) : complaints.length === 0 ? (
          <EmptyState
            title="No complaints match your criteria"
            description="Adjust your search or filter selections."
          />
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <th className="py-2.5 pr-3">Reference</th>
                    <th className="py-2.5 pr-3">Title</th>
                    <th className="py-2.5 pr-3">Category</th>
                    <th className="py-2.5 pr-3">Ward</th>
                    <th className="py-2.5 pr-3">Priority</th>
                    <th className="py-2.5 pr-3">Status</th>
                    <th className="py-2.5 pr-3">Assigned Officer</th>
                    <th className="py-2.5">Created</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {complaints.map((c) => (
                    <tr key={c.id} className="hover:bg-slate-50">
                      <td className="py-3 pr-3 font-mono text-xs font-semibold text-civic-navy">
                        <Link to={`/complaints/${c.id}`} className="hover:underline">
                          {c.reference_number}
                        </Link>
                      </td>
                      <td className="py-3 pr-3 font-medium text-slate-900">
                        <Link to={`/complaints/${c.id}`} className="hover:text-civic-navy">
                          {c.title}
                        </Link>
                        {c.is_overdue && (
                          <span className="ml-2 rounded bg-red-100 px-1.5 py-0.5 text-[10px] font-bold text-red-800">
                            OVERDUE
                          </span>
                        )}
                      </td>
                      <td className="py-3 pr-3 text-xs text-slate-600">{c.category_name}</td>
                      <td className="py-3 pr-3 text-xs text-slate-600">{c.ward_name}</td>
                      <td className="py-3 pr-3">
                        <PriorityBadge priority={c.priority} />
                      </td>
                      <td className="py-3 pr-3">
                        <StatusBadge status={c.status} />
                      </td>
                      <td className="py-3 pr-3 text-xs text-slate-600">
                        {c.assigned_officer_name || "Unassigned"}
                      </td>
                      <td className="py-3 text-xs text-slate-500">
                        {new Date(c.created_at).toLocaleDateString()}
                      </td>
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
