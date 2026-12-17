import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  Clock,
  FilePlus2,
  TrendingUp,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useAuth } from "../contexts/AuthContext";
import { ROLES } from "../constants/roles";
import { analyticsService } from "../services/analyticsService";
import { complaintService } from "../services/complaintService";
import { Card, StatCard } from "../components/ui/Card";
import { StatusBadge, PriorityBadge } from "../components/ui/Badge";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { Button } from "../components/ui/Button";

export function DashboardPage() {
  const { user, hasRole } = useAuth();
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState(null);
  const [recentComplaints, setRecentComplaints] = useState([]);
  const [categoryData, setCategoryData] = useState([]);

  useEffect(() => {
    let active = true;
    async function loadDashboard() {
      try {
        if (hasRole(ROLES.CITIZEN)) {
          const data = await analyticsService.citizenDashboard();
          if (!active) return;
          setStats(data.stats);
          setRecentComplaints(data.recent_complaints || []);
        } else {
          const [overview, listRes, cats] = await Promise.all([
            analyticsService.overview(),
            complaintService.list({ page_size: 6 }),
            analyticsService.categories(),
          ]);
          if (!active) return;
          setStats(overview);
          setRecentComplaints(listRes.results || []);
          setCategoryData(cats || []);
        }
      } catch {
        // Handled cleanly via empty state
      } finally {
        if (active) setLoading(false);
      }
    }
    loadDashboard();
    return () => {
      active = false;
    };
  }, [hasRole]);

  if (loading) return <LoadingSpinner label="Loading dashboard..." />;

  const isCitizen = hasRole(ROLES.CITIZEN);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Welcome, {user?.full_name}</h1>
          <p className="text-sm text-slate-500">
            {isCitizen
              ? "Track your submitted grievances and municipal service requests."
              : "Operational overview of civic grievances, SLA compliance, and resolution progress."}
          </p>
        </div>
        {isCitizen && (
          <Link to="/complaints/new">
            <Button>
              <FilePlus2 className="h-4 w-4" />
              Submit New Grievance
            </Button>
          </Link>
        )}
      </div>

      {stats && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard
            label="Total Complaints"
            value={stats.total_complaints ?? 0}
            icon={ClipboardList}
            tone="navy"
          />
          <StatCard
            label={isCitizen ? "Pending / Active" : "Pending Resolution"}
            value={stats.pending_complaints ?? 0}
            icon={Clock}
            tone="amber"
          />
          <StatCard
            label="Resolved"
            value={stats.resolved_complaints ?? 0}
            icon={CheckCircle2}
            tone="sage"
            hint={
              stats.resolution_rate !== undefined
                ? `${stats.resolution_rate}% resolution rate`
                : undefined
            }
          />
          {isCitizen ? (
            <StatCard
              label="Avg. Resolution Time"
              value={`${stats.average_resolution_hours ?? 0}h`}
              icon={TrendingUp}
              tone="navy"
            />
          ) : (
            <StatCard
              label="Overdue / SLA Breach"
              value={stats.overdue_complaints ?? 0}
              icon={AlertTriangle}
              tone="crimson"
              hint={`SLA Compliance: ${stats.sla_compliance_percentage ?? 100}%`}
            />
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card
          title="Recent Complaints"
          className={isCitizen ? "lg:col-span-3" : "lg:col-span-2"}
          actions={
            <Link to="/complaints" className="text-xs font-medium text-civic-navy hover:underline">
              View all
            </Link>
          }
        >
          {recentComplaints.length === 0 ? (
            <p className="py-6 text-center text-sm text-slate-500">No complaints recorded yet.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                    <th className="py-2 pr-3">Reference</th>
                    <th className="py-2 pr-3">Title</th>
                    <th className="py-2 pr-3">Priority</th>
                    <th className="py-2 pr-3">Status</th>
                    <th className="py-2">Submitted</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {recentComplaints.map((c) => (
                    <tr key={c.id} className="hover:bg-slate-50">
                      <td className="py-2.5 pr-3 font-mono text-xs font-semibold text-civic-navy">
                        <Link to={`/complaints/${c.id}`} className="hover:underline">
                          {c.reference_number}
                        </Link>
                      </td>
                      <td className="py-2.5 pr-3 font-medium text-slate-800">{c.title}</td>
                      <td className="py-2.5 pr-3">
                        <PriorityBadge priority={c.priority} />
                      </td>
                      <td className="py-2.5 pr-3">
                        <StatusBadge status={c.status} />
                      </td>
                      <td className="py-2.5 text-xs text-slate-500">
                        {new Date(c.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>

        {!isCitizen && (
          <Card title="By Category" subtitle="Distribution across civic services">
            {categoryData.length === 0 ? (
              <p className="py-8 text-center text-xs text-slate-500">No category data available.</p>
            ) : (
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={categoryData.slice(0, 6)} layout="vertical" margin={{ left: 10 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                    <YAxis
                      type="category"
                      dataKey="category__name"
                      width={110}
                      tick={{ fontSize: 11 }}
                    />
                    <Tooltip />
                    <Bar dataKey="total" fill="#1E3A5F" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </Card>
        )}
      </div>
    </div>
  );
}
