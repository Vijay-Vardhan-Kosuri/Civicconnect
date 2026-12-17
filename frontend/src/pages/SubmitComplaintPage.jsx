import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { MapPin, Upload } from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { complaintService } from "../services/complaintService";
import { locationService } from "../services/locationService";
import { complaintSchema } from "../validations/schemas";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { ComplaintLocationPicker } from "../components/complaints/ComplaintMap";

export function SubmitComplaintPage() {
  const { user } = useAuth();
  const { toast } = useToast();
  const navigate = useNavigate();

  const [categories, setCategories] = useState([]);
  const [subcategories, setSubcategories] = useState([]);
  const [municipalities, setMunicipalities] = useState([]);
  const [wards, setWards] = useState([]);
  const [files, setFiles] = useState([]);

  const {
    register,
    handleSubmit,
    watch,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(complaintSchema),
    defaultValues: {
      title: "",
      description: "",
      category: "",
      subcategory: "",
      municipality: user?.municipality ? String(user.municipality) : "",
      ward: user?.ward ? String(user.ward) : "",
      exact_location: "",
      address: user?.address || "",
      priority: "MEDIUM",
      preferred_contact_method: "EMAIL",
      latitude: 19.076,
      longitude: 72.8777,
    },
  });

  const selectedCategory = watch("category");
  const selectedMunicipality = watch("municipality");
  const latitude = watch("latitude");
  const longitude = watch("longitude");

  useEffect(() => {
    complaintService
      .categories({ is_active: true })
      .then((res) => setCategories(res.results || res))
      .catch(() => {});
    locationService
      .municipalities({ is_active: true })
      .then((res) => setMunicipalities(res.results || res))
      .catch(() => {});
  }, []);

  useEffect(() => {
    const cat = categories.find((c) => String(c.id) === String(selectedCategory));
    setSubcategories(cat?.subcategories || []);
    setValue("subcategory", "");
  }, [selectedCategory, categories, setValue]);

  useEffect(() => {
    if (!selectedMunicipality) {
      setWards([]);
      return;
    }
    locationService
      .wards({ municipality: selectedMunicipality, is_active: true })
      .then((res) => setWards(res.results || res))
      .catch(() => {});
  }, [selectedMunicipality]);

  const onSubmit = async (values) => {
    try {
      const payload = {
        ...values,
        category: Number(values.category),
        subcategory: values.subcategory ? Number(values.subcategory) : null,
        municipality: Number(values.municipality),
        ward: Number(values.ward),
        latitude: values.latitude ? Number(values.latitude) : null,
        longitude: values.longitude ? Number(values.longitude) : null,
      };
      const created = await complaintService.create(payload);

      for (const file of files) {
        const fd = new FormData();
        fd.append("complaint", created.id);
        fd.append(
          "attachment_type",
          file.type === "application/pdf" ? "SUPPORTING_DOC" : "COMPLAINT_PHOTO"
        );
        fd.append("file", file);
        await complaintService.uploadAttachment(fd);
      }

      toast.success(`Grievance submitted! Reference: ${created.reference_number}`);
      navigate(`/complaints/${created.id}`);
    } catch (err) {
      toast.error(extractApiError(err, "Failed to submit complaint."));
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <Breadcrumbs items={[{ label: "Complaints", to: "/complaints" }, { label: "Submit Grievance" }]} />

      <Card
        title="Submit a Civic Grievance"
        subtitle="Provide accurate location and details so the relevant municipal department can act promptly."
      >
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div className="sm:col-span-2">
              <label htmlFor="title" className="block text-xs font-medium text-slate-700">
                Complaint Title *
              </label>
              <input
                id="title"
                {...register("title")}
                placeholder="e.g., Water main leak on 4th Cross Street"
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              />
              {errors.title && <p className="mt-1 text-xs text-red-600">{errors.title.message}</p>}
            </div>

            <div>
              <label htmlFor="category" className="block text-xs font-medium text-slate-700">
                Category *
              </label>
              <select
                id="category"
                {...register("category")}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              >
                <option value="">Select Category</option>
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
              {errors.category && (
                <p className="mt-1 text-xs text-red-600">{errors.category.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="subcategory" className="block text-xs font-medium text-slate-700">
                Subcategory
              </label>
              <select
                id="subcategory"
                {...register("subcategory")}
                disabled={!subcategories.length}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none disabled:bg-slate-100"
              >
                <option value="">Optional Subcategory</option>
                {subcategories.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="municipality" className="block text-xs font-medium text-slate-700">
                Municipality *
              </label>
              <select
                id="municipality"
                {...register("municipality")}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              >
                <option value="">Select Municipality</option>
                {municipalities.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </select>
              {errors.municipality && (
                <p className="mt-1 text-xs text-red-600">{errors.municipality.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="ward" className="block text-xs font-medium text-slate-700">
                Ward *
              </label>
              <select
                id="ward"
                {...register("ward")}
                disabled={!selectedMunicipality}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none disabled:bg-slate-100"
              >
                <option value="">Select Ward</option>
                {wards.map((w) => (
                  <option key={w.id} value={w.id}>
                    Ward {w.ward_number} – {w.name}
                  </option>
                ))}
              </select>
              {errors.ward && <p className="mt-1 text-xs text-red-600">{errors.ward.message}</p>}
            </div>

            <div>
              <label htmlFor="priority" className="block text-xs font-medium text-slate-700">
                Urgency / Priority
              </label>
              <select
                id="priority"
                {...register("priority")}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              >
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
                <option value="CRITICAL">Critical</option>
              </select>
            </div>

            <div>
              <label
                htmlFor="preferred_contact_method"
                className="block text-xs font-medium text-slate-700"
              >
                Preferred Contact Method
              </label>
              <select
                id="preferred_contact_method"
                {...register("preferred_contact_method")}
                className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              >
                <option value="EMAIL">Email</option>
                <option value="SMS">SMS</option>
                <option value="IN_APP">In-App Notification</option>
              </select>
            </div>

            <div className="sm:col-span-2">
              <label htmlFor="description" className="block text-xs font-medium text-slate-700">
                Detailed Description *
              </label>
              <textarea
                id="description"
                rows={4}
                {...register("description")}
                placeholder="Describe the issue, severity, and any safety hazards..."
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              />
              {errors.description && (
                <p className="mt-1 text-xs text-red-600">{errors.description.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="exact_location" className="block text-xs font-medium text-slate-700">
                Landmark / Exact Location *
              </label>
              <input
                id="exact_location"
                {...register("exact_location")}
                placeholder="e.g., Opposite Central Bank, Main Road"
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              />
              {errors.exact_location && (
                <p className="mt-1 text-xs text-red-600">{errors.exact_location.message}</p>
              )}
            </div>

            <div>
              <label htmlFor="address" className="block text-xs font-medium text-slate-700">
                Street Address *
              </label>
              <input
                id="address"
                {...register("address")}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-civic-navy focus:outline-none"
              />
              {errors.address && (
                <p className="mt-1 text-xs text-red-600">{errors.address.message}</p>
              )}
            </div>
          </div>

          <div>
            <div className="mb-1.5 flex items-center justify-between">
              <span className="flex items-center gap-1.5 text-xs font-medium text-slate-700">
                <MapPin className="h-3.5 w-3.5 text-civic-navy" />
                Pin Location on Map (Click on map to set coordinates)
              </span>
              <span className="font-mono text-xs text-slate-500">
                {latitude}, {longitude}
              </span>
            </div>
            <ComplaintLocationPicker
              latitude={latitude}
              longitude={longitude}
              onChange={({ lat, lng }) => {
                setValue("latitude", lat);
                setValue("longitude", lng);
              }}
            />
          </div>

          <div>
            <label htmlFor="attachments" className="block text-xs font-medium text-slate-700">
              Photographs or Supporting Documents (JPEG, PNG, WebP, PDF up to 10MB)
            </label>
            <div className="mt-1 flex items-center gap-3 rounded-md border border-dashed border-slate-300 bg-slate-50 p-4">
              <Upload className="h-5 w-5 text-slate-400" />
              <input
                id="attachments"
                type="file"
                multiple
                accept="image/jpeg,image/png,image/webp,application/pdf"
                onChange={(e) => setFiles(Array.from(e.target.files || []))}
                className="text-xs text-slate-600"
              />
            </div>
            {files.length > 0 && (
              <p className="mt-1 text-xs text-slate-500">{files.length} file(s) selected.</p>
            )}
          </div>

          <div className="flex justify-end gap-3 border-t border-slate-200 pt-4">
            <Button variant="outline" onClick={() => navigate("/complaints")}>
              Cancel
            </Button>
            <Button type="submit" loading={isSubmitting}>
              Submit Grievance
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
}
