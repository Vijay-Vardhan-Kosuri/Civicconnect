import React, { useCallback, useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { departmentService } from "../services/departmentService";
import { locationService } from "../services/locationService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function DepartmentsPage() {
  const { toast } = useToast();
  const [departments, setDepartments] = useState([]);
  const [municipalities, setMunicipalities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    municipality: "",
    name: "",
    code: "",
    description: "",
    contact_email: "",
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [deptRes, muniRes] = await Promise.all([
        departmentService.list(),
        locationService.municipalities(),
      ]);
      setDepartments(deptRes.results || deptRes);
      setMunicipalities(muniRes.results || muniRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleCreate = async (e) => {
    e.preventDefault();
    try {
      await departmentService.create({ ...form, municipality: Number(form.municipality) });
      toast.success("Department created.");
      setModalOpen(false);
      setForm({ municipality: "", name: "", code: "", description: "", contact_email: "" });
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  const handleDeactivate = async (id) => {
    try {
      await departmentService.deactivate(id);
      toast.success("Department deactivated.");
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "Departments" }]} />
      <Card
        title="Municipal Departments"
        actions={
          <Button size="sm" onClick={() => setModalOpen(true)}>
            <Plus className="h-4 w-4" />
            Add Department
          </Button>
        }
      >
        {loading ? (
          <LoadingSpinner />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                  <th className="py-2 pr-3">Code</th>
                  <th className="py-2 pr-3">Department</th>
                  <th className="py-2 pr-3">Municipality</th>
                  <th className="py-2 pr-3">Head Admin</th>
                  <th className="py-2 pr-3">Open / Total</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {departments.map((d) => (
                  <tr key={d.id}>
                    <td className="py-2.5 pr-3 font-mono text-xs font-semibold">{d.code}</td>
                    <td className="py-2.5 pr-3 font-medium text-slate-900">{d.name}</td>
                    <td className="py-2.5 pr-3 text-xs text-slate-600">{d.municipality_name}</td>
                    <td className="py-2.5 pr-3 text-xs text-slate-600">
                      {d.head_admin_name || "Unassigned"}
                    </td>
                    <td className="py-2.5 pr-3 text-xs">
                      {d.open_complaints} / {d.total_complaints}
                    </td>
                    <td className="py-2.5 pr-3">
                      <span
                        className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                          d.is_active
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-slate-100 text-slate-500"
                        }`}
                      >
                        {d.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="py-2.5">
                      {d.is_active && (
                        <Button size="sm" variant="outline" onClick={() => handleDeactivate(d.id)}>
                          Deactivate
                        </Button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Modal isOpen={modalOpen} onClose={() => setModalOpen(false)} title="Create Department">
        <form onSubmit={handleCreate} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">Municipality *</label>
            <select
              required
              value={form.municipality}
              onChange={(e) => setForm((p) => ({ ...p, municipality: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="">Select Municipality</option>
              {municipalities.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Department Name *</label>
            <input
              required
              value={form.name}
              onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Code *</label>
            <input
              required
              value={form.code}
              onChange={(e) => setForm((p) => ({ ...p, code: e.target.value.toUpperCase() }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Contact Email</label>
            <input
              type="email"
              value={form.contact_email}
              onChange={(e) => setForm((p) => ({ ...p, contact_email: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit">Create</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
