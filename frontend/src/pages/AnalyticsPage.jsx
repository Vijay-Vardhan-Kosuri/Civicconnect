import React, { useCallback, useEffect, useState } from "react";
import { Download } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useToast } from "../contexts/ToastContext";
import { analyticsService } from "../services/analyticsService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card, StatCard } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

const CHART_COLORS = ["#1E3A5F", "#2D6A4F", "#B45309", "#0369A1", "#6D28D9", "#991B1B"];

export function AnalyticsPage() {
  const { toast } = useToast();
  const [loading, setLoading] = useState(true);
  const [overview, setOverview] = useState(null);
  const [departments, setDepartments] = useState([]);
  const [categories, setCategories] = useState([]);
  const [trends, setTrends] = useState([]);
  const [filters, setFilters] = useState({ start_date: "", end_date: "" });

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    try {
      const params = {};
      if (filters.start_date) params.start_date = filters.start_date;
      if (filters.end_date) params.end_date = filters.end_date;

      const [ov, dept, cat, tr] = await Promise.all([
        analyticsService.overview(params),
        analyticsService.departments(params),
        analyticsService.categories(params),
        analyticsService.trends(params),
      ]);
      setOverview(ov);
      setDepartments(dept || []);
      setCategories(cat || []);
      setTrends(tr || []);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  const handleExport = async (fmt) => {
    try {
      await analyticsService.exportReport(fmt, filters);
      toast.success(`Exported ${fmt.toUpperCase()} report.`);
    } catch {
      toast.error("Failed to generate export.");
    }
  };

  if (loading) return <LoadingSpinner label="Computing analytics..." />;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: "Analytics & Reports" }]} />

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Municipal Analytics & Reporting</h1>
          <p className="text-xs text-slate-500">
            Live database metrics across departments, wards, categories, and SLA compliance.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <input
            type="date"
            aria-label="Start date"
            value={filters.start_date}
            onChange={(e) => setFilters((p) => ({ ...p, start_date: e.target.value }))}
            className="rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
          />
          <input
            type="date"
            aria-label="End date"
            value={filters.end_date}
            onChange={(e) => setFilters((p) => ({ ...p, end_date: e.target.value }))}
            className="rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
          />
          <Button size="sm" variant="outline" onClick={() => handleExport("csv")}>
            <Download className="h-3.5 w-3.5" />
            CSV
          </Button>
          <Button size="sm" variant="outline" onClick={() => handleExport("excel")}>
            <Download className="h-3.5 w-3.5" />
            Excel
          </Button>
          <Button size="sm" variant="primary" onClick={() => handleExport("pdf")}>
            <Download className="h-3.5 w-3.5" />
            PDF
          </Button>
        </div>
      </div>

      {overview && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Total Grievances" value={overview.total_complaints} tone="navy" />
          <StatCard
            label="Resolution Rate"
            value={`${overview.resolution_rate}%`}
            tone="sage"
            hint={`${overview.resolved_complaints} resolved`}
          />
          <StatCard
            label="SLA Compliance"
            value={`${overview.sla_compliance_percentage}%`}
            tone="navy"
          />
          <StatCard
            label="Avg. Resolution Time"
            value={`${overview.average_resolution_hours}h`}
            tone="amber"
          />
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card title="Department Performance">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={departments}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="department__code" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="resolved" name="Resolved" fill="#2D6A4F" />
                <Bar dataKey="pending" name="Pending" fill="#1E3A5F" />
                <Bar dataKey="overdue" name="Overdue" fill="#991B1B" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card title="Monthly Complaint Trends">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                <XAxis dataKey="month" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="submitted" name="Submitted" stroke="#1E3A5F" strokeWidth={2} />
                <Line type="monotone" dataKey="resolved" name="Resolved" stroke="#2D6A4F" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card title="Category Distribution" className="lg:col-span-2">
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={categories}
                  dataKey="total"
                  nameKey="category__name"
                  cx="50%"
                  cy="50%"
                  outerRadius={95}
                  label
                >
                  {categories.map((_, idx) => (
                    <Cell key={idx} fill={CHART_COLORS[idx % CHART_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>
    </div>
  );
}
