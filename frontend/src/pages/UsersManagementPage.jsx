import React, { useCallback, useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { userService } from "../services/userService";
import { departmentService } from "../services/departmentService";
import { locationService } from "../services/locationService";
import { ROLE_LABELS } from "../constants/roles";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function UsersManagementPage() {
  const { toast } = useToast();
  const [users, setUsers] = useState([]);
  const [roles, setRoles] = useState([]);
  const [municipalities, setMunicipalities] = useState([]);
  const [departments, setDepartments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone_number: "",
    password: "",
    role: "",
    municipality: "",
    department: "",
    designation: "",
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [uRes, mRes, dRes] = await Promise.all([
        userService.list(),
        locationService.municipalities(),
        departmentService.list(),
      ]);
      setUsers(uRes.results || uRes);
      setMunicipalities(mRes.results || mRes);
      setDepartments(dRes.results || dRes);
      userService
        .roles()
        .then((r) => setRoles(r.results || r))
        .catch(() => {});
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
      await userService.create({
        ...form,
        role: form.role ? Number(form.role) : null,
        municipality: form.municipality ? Number(form.municipality) : null,
        department: form.department ? Number(form.department) : null,
      });
      toast.success("User account created.");
      setModalOpen(false);
      setForm({
        full_name: "",
        email: "",
        phone_number: "",
        password: "",
        role: "",
        municipality: "",
        department: "",
        designation: "",
      });
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  const toggleActive = async (u) => {
    try {
      if (u.is_active) {
        await userService.deactivate(u.id);
        toast.info(`Deactivated ${u.email}`);
      } else {
        await userService.activate(u.id);
        toast.success(`Activated ${u.email}`);
      }
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "User Management" }]} />
      <Card
        title="Staff & User Accounts"
        actions={
          <Button size="sm" onClick={() => setModalOpen(true)}>
            <Plus className="h-4 w-4" />
            Create User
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
                  <th className="py-2 pr-3">Name</th>
                  <th className="py-2 pr-3">Email</th>
                  <th className="py-2 pr-3">Role</th>
                  <th className="py-2 pr-3">Department</th>
                  <th className="py-2 pr-3">Status</th>
                  <th className="py-2">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {users.map((u) => (
                  <tr key={u.id}>
                    <td className="py-2.5 pr-3 font-medium text-slate-900">{u.full_name}</td>
                    <td className="py-2.5 pr-3 text-xs text-slate-600">{u.email}</td>
                    <td className="py-2.5 pr-3 text-xs font-medium text-civic-navy">
                      {ROLE_LABELS[u.role_code] || u.role_code}
                    </td>
                    <td className="py-2.5 pr-3 text-xs text-slate-600">
                      {u.department_name || u.municipality_name || "—"}
                    </td>
                    <td className="py-2.5 pr-3">
                      <span
                        className={`rounded-full px-2 py-0.5 text-xs ${
                          u.is_active
                            ? "bg-emerald-50 text-emerald-700"
                            : "bg-red-50 text-red-700"
                        }`}
                      >
                        {u.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="py-2.5">
                      <Button size="sm" variant="outline" onClick={() => toggleActive(u)}>
                        {u.is_active ? "Deactivate" : "Activate"}
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Modal isOpen={modalOpen} onClose={() => setModalOpen(false)} title="Create Staff / User">
        <form onSubmit={handleCreate} className="space-y-3">
          <input
            required
            placeholder="Full Name"
            value={form.full_name}
            onChange={(e) => setForm((p) => ({ ...p, full_name: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            required
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            required
            type="password"
            placeholder="Initial Password (min 8 chars)"
            value={form.password}
            onChange={(e) => setForm((p) => ({ ...p, password: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <select
            required
            value={form.role}
            onChange={(e) => setForm((p) => ({ ...p, role: e.target.value }))}
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="">Select Role</option>
            {roles.map((r) => (
              <option key={r.id} value={r.id}>
                {r.name}
              </option>
            ))}
          </select>
          <select
            value={form.municipality}
            onChange={(e) => setForm((p) => ({ ...p, municipality: e.target.value }))}
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="">Municipality (Optional)</option>
            {municipalities.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
          <select
            value={form.department}
            onChange={(e) => setForm((p) => ({ ...p, department: e.target.value }))}
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="">Department (Optional)</option>
            {departments.map((d) => (
              <option key={d.id} value={d.id}>
                {d.name}
              </option>
            ))}
          </select>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit">Create Account</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
