import React, { useCallback, useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { locationService } from "../services/locationService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function LocationsPage() {
  const { toast } = useToast();
  const [municipalities, setMunicipalities] = useState([]);
  const [wards, setWards] = useState([]);
  const [loading, setLoading] = useState(true);
  const [muniModal, setMuniModal] = useState(false);
  const [wardModal, setWardModal] = useState(false);
  const [muniForm, setMuniForm] = useState({ name: "", code: "", state: "" });
  const [wardForm, setWardForm] = useState({ municipality: "", name: "", ward_number: "", postal_code: "" });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [mRes, wRes] = await Promise.all([
        locationService.municipalities(),
        locationService.wards(),
      ]);
      setMunicipalities(mRes.results || mRes);
      setWards(wRes.results || wRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const createMunicipality = async (e) => {
    e.preventDefault();
    try {
      await locationService.createMunicipality(muniForm);
      toast.success("Municipality added.");
      setMuniModal(false);
      setMuniForm({ name: "", code: "", state: "" });
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  const createWard = async (e) => {
    e.preventDefault();
    try {
      await locationService.createWard({
        ...wardForm,
        municipality: Number(wardForm.municipality),
      });
      toast.success("Ward added.");
      setWardModal(false);
      setWardForm({ municipality: "", name: "", ward_number: "", postal_code: "" });
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: "Municipalities & Wards" }]} />

      <Card
        title="Municipalities"
        actions={
          <Button size="sm" onClick={() => setMuniModal(true)}>
            <Plus className="h-4 w-4" />
            Add Municipality
          </Button>
        }
      >
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2 pr-3">Code</th>
                <th className="py-2 pr-3">Name</th>
                <th className="py-2 pr-3">State</th>
                <th className="py-2">Wards</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {municipalities.map((m) => (
                <tr key={m.id}>
                  <td className="py-2 pr-3 font-mono text-xs">{m.code}</td>
                  <td className="py-2 pr-3 font-medium">{m.name}</td>
                  <td className="py-2 pr-3 text-xs text-slate-600">{m.state}</td>
                  <td className="py-2 text-xs">{m.ward_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Card
        title="Municipal Wards"
        actions={
          <Button size="sm" onClick={() => setWardModal(true)}>
            <Plus className="h-4 w-4" />
            Add Ward
          </Button>
        }
      >
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <th className="py-2 pr-3">Ward #</th>
                <th className="py-2 pr-3">Name</th>
                <th className="py-2 pr-3">Municipality</th>
                <th className="py-2">Postal Code</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {wards.map((w) => (
                <tr key={w.id}>
                  <td className="py-2 pr-3 font-mono text-xs">{w.ward_number}</td>
                  <td className="py-2 pr-3 font-medium">{w.name}</td>
                  <td className="py-2 pr-3 text-xs text-slate-600">{w.municipality_name}</td>
                  <td className="py-2 text-xs">{w.postal_code}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Modal isOpen={muniModal} onClose={() => setMuniModal(false)} title="Add Municipality">
        <form onSubmit={createMunicipality} className="space-y-3">
          <input
            required
            placeholder="Municipality Name"
            value={muniForm.name}
            onChange={(e) => setMuniForm((p) => ({ ...p, name: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            required
            placeholder="Code (e.g. WEST-MUNI)"
            value={muniForm.code}
            onChange={(e) => setMuniForm((p) => ({ ...p, code: e.target.value.toUpperCase() }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            required
            placeholder="State"
            value={muniForm.state}
            onChange={(e) => setMuniForm((p) => ({ ...p, state: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setMuniModal(false)}>
              Cancel
            </Button>
            <Button type="submit">Save</Button>
          </div>
        </form>
      </Modal>

      <Modal isOpen={wardModal} onClose={() => setWardModal(false)} title="Add Ward">
        <form onSubmit={createWard} className="space-y-3">
          <select
            required
            value={wardForm.municipality}
            onChange={(e) => setWardForm((p) => ({ ...p, municipality: e.target.value }))}
            className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="">Select Municipality</option>
            {municipalities.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
          <input
            required
            placeholder="Ward Number (e.g. W-05)"
            value={wardForm.ward_number}
            onChange={(e) => setWardForm((p) => ({ ...p, ward_number: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            required
            placeholder="Ward Name"
            value={wardForm.name}
            onChange={(e) => setWardForm((p) => ({ ...p, name: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <input
            placeholder="Postal Code"
            value={wardForm.postal_code}
            onChange={(e) => setWardForm((p) => ({ ...p, postal_code: e.target.value }))}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setWardModal(false)}>
              Cancel
            </Button>
            <Button type="submit">Save</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
