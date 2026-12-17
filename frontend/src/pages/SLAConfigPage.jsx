import React, { useCallback, useEffect, useState } from "react";
import { Play, Plus } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { ROLES } from "../constants/roles";
import { escalationService } from "../services/escalationService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function SLAConfigPage() {
  const { hasRole } = useAuth();
  const { toast } = useToast();
  const [policies, setPolicies] = useState([]);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [policyModal, setPolicyModal] = useState(false);
  const [policyForm, setPolicyForm] = useState({
    name: "",
    priority: "HIGH",
    target_hours: 48,
    target_type: "CALENDAR_HOURS",
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [pRes, eRes] = await Promise.all([
        escalationService.policies(),
        escalationService.events(),
      ]);
      setPolicies(pRes.results || pRes);
      setEvents(eRes.results || eRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleRunCheck = async () => {
    try {
      const res = await escalationService.runSlaCheck();
      toast.info(`SLA sweep completed. Escalated ${res.escalated_count} overdue complaint(s).`);
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  const handleAcknowledge = async (id) => {
    try {
      await escalationService.acknowledgeEvent(id);
      toast.success("Escalation acknowledged.");
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  const handleCreatePolicy = async (e) => {
    e.preventDefault();
    try {
      await escalationService.createPolicy(policyForm);
      toast.success("SLA policy created.");
      setPolicyModal(false);
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: "SLA & Escalations" }]} />

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">SLA Policies & Escalation Monitor</h1>
          <p className="text-xs text-slate-500">
            Configure resolution targets and review overdue escalations.
          </p>
        </div>
        <div className="flex gap-2">
          {hasRole(ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN) && (
            <Button variant="warning" size="sm" onClick={handleRunCheck}>
              <Play className="h-3.5 w-3.5" />
              Run SLA Breach Check
            </Button>
          )}
          {hasRole(ROLES.SUPER_ADMIN) && (
            <Button size="sm" onClick={() => setPolicyModal(true)}>
              <Plus className="h-4 w-4" />
              New SLA Policy
            </Button>
          )}
        </div>
      </div>

      <Card title="Configured SLA Policies">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2 pr-3">Policy Name</th>
                <th className="py-2 pr-3">Category</th>
                <th className="py-2 pr-3">Priority</th>
                <th className="py-2 pr-3">Target Hours</th>
                <th className="py-2">Target Mode</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {policies.map((p) => (
                <tr key={p.id}>
                  <td className="py-2 pr-3 font-medium">{p.name}</td>
                  <td className="py-2 pr-3 text-xs text-slate-600">{p.category_name || "Global"}</td>
                  <td className="py-2 pr-3 text-xs font-semibold">{p.priority}</td>
                  <td className="py-2 pr-3 text-xs">{p.target_hours}h</td>
                  <td className="py-2 text-xs text-slate-600">{p.target_type}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Card title="Escalation Events">
        {events.length === 0 ? (
          <p className="py-4 text-sm text-slate-500">No escalation events recorded.</p>
        ) : (
          <div className="space-y-3">
            {events.map((ev) => (
              <div
                key={ev.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-3.5"
              >
                <div>
                  <p className="text-sm font-semibold text-slate-900">
                    {ev.complaint_reference} – Level {ev.escalation_level}
                  </p>
                  <p className="text-xs text-slate-600">{ev.reason}</p>
                  <p className="text-[11px] text-slate-400">
                    {new Date(ev.created_at).toLocaleString()} •{" "}
                    {ev.is_automatic ? "Automatic SLA Escalation" : "Manual Escalation"}
                  </p>
                </div>
                {!ev.acknowledged ? (
                  <Button size="sm" variant="outline" onClick={() => handleAcknowledge(ev.id)}>
                    Acknowledge
                  </Button>
                ) : (
                  <span className="rounded bg-emerald-50 px-2 py-0.5 text-xs text-emerald-700">
                    Acknowledged
                  </span>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>

      <Modal isOpen={policyModal} onClose={() => setPolicyModal(false)} title="Create SLA Policy">
        <form onSubmit={handleCreatePolicy} className="space-y-3">
          <input
            required
            placeholder="Policy Name"
            value={policyForm.name}
            onChange={(e) => setPolicyForm((p) => ({ ...p, name: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <select
            value={policyForm.priority}
            onChange={(e) => setPolicyForm((p) => ({ ...p, priority: e.target.value }))}
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="LOW">LOW</option>
            <option value="MEDIUM">MEDIUM</option>
            <option value="HIGH">HIGH</option>
            <option value="CRITICAL">CRITICAL</option>
          </select>
          <input
            type="number"
            min={1}
            required
            value={policyForm.target_hours}
            onChange={(e) => setPolicyForm((p) => ({ ...p, target_hours: Number(e.target.value) }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <select
            value={policyForm.target_type}
            onChange={(e) => setPolicyForm((p) => ({ ...p, target_type: e.target.value }))}
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="CALENDAR_HOURS">Calendar Hours</option>
            <option value="WORKING_HOURS">Working Hours</option>
          </select>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" onClick={() => setPolicyModal(false)}>
              Cancel
            </Button>
            <Button type="submit">Save Policy</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
