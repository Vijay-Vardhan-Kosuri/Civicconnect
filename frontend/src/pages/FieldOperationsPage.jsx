import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CheckCircle2, ClipboardCheck, Wrench } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { fieldOpsService } from "../services/fieldOpsService";
import { complaintService } from "../services/complaintService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { StatusBadge, PriorityBadge } from "../components/ui/Badge";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { EmptyState } from "../components/ui/EmptyState";

export function FieldOperationsPage() {
  const { toast } = useToast();
  const [tasks, setTasks] = useState([]);
  const [filter, setFilter] = useState("pending");
  const [loading, setLoading] = useState(true);
  const [activeTask, setActiveTask] = useState(null);
  const [progressOpen, setProgressOpen] = useState(false);
  const [resolutionOpen, setResolutionOpen] = useState(false);
  const [progressForm, setProgressForm] = useState({
    activity_type: "INVESTIGATION_NOTE",
    notes: "",
    new_status: "IN_PROGRESS",
  });
  const [resolutionForm, setResolutionForm] = useState({
    resolution_description: "",
    observations: "",
    work_completed_at: new Date().toISOString().slice(0, 16),
  });
  const [evidenceFiles, setEvidenceFiles] = useState([]);
  const [submitting, setSubmitting] = useState(false);

  const loadTasks = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fieldOpsService.tasks({ status: filter === "all" ? "" : filter });
      setTasks(data || []);
    } catch {
      setTasks([]);
    } finally {
      setLoading(false);
    }
  }, [filter]);

  useEffect(() => {
    loadTasks();
  }, [loadTasks]);

  const handleProgressSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await fieldOpsService.addProgress(activeTask.id, progressForm);
      toast.success("Field progress updated.");
      setProgressOpen(false);
      setProgressForm({ activity_type: "INVESTIGATION_NOTE", notes: "", new_status: "IN_PROGRESS" });
      await loadTasks();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleResolutionSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await fieldOpsService.submitResolution(activeTask.id, {
        ...resolutionForm,
        work_completed_at: new Date(resolutionForm.work_completed_at).toISOString(),
      });
      for (const file of evidenceFiles) {
        const fd = new FormData();
        fd.append("complaint", activeTask.id);
        fd.append("resolution_submission", res.id);
        fd.append("attachment_type", "AFTER_PHOTO");
        fd.append("file", file);
        await complaintService.uploadAttachment(fd);
      }
      toast.success("Resolution evidence submitted for Department Admin approval.");
      setResolutionOpen(false);
      setEvidenceFiles([]);
      await loadTasks();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "Field Operations" }]} />

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Field Officer Work Dashboard</h1>
          <p className="text-xs text-slate-500">
            Manage daily assignments, record site investigations, and submit completion evidence.
          </p>
        </div>
        <div className="flex gap-2">
          {["pending", "completed", "all"].map((tab) => (
            <Button
              key={tab}
              size="sm"
              variant={filter === tab ? "primary" : "outline"}
              onClick={() => setFilter(tab)}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </Button>
          ))}
        </div>
      </div>

      <Card>
        {loading ? (
          <LoadingSpinner />
        ) : tasks.length === 0 ? (
          <EmptyState title="No assigned tasks" description="You have no assignments in this view." />
        ) : (
          <div className="space-y-3">
            {tasks.map((task) => (
              <div
                key={task.id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-slate-200 p-4"
              >
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <Link
                      to={`/complaints/${task.id}`}
                      className="font-mono text-xs font-bold text-civic-navy hover:underline"
                    >
                      {task.reference_number}
                    </Link>
                    <PriorityBadge priority={task.priority} />
                    <StatusBadge status={task.status} />
                  </div>
                  <h3 className="text-sm font-semibold text-slate-900">{task.title}</h3>
                  <p className="text-xs text-slate-500">
                    {task.exact_location} • Ward {task.ward_number} ({task.ward_name})
                  </p>
                </div>

                {!["RESOLVED", "CLOSED", "REJECTED", "RESOLUTION_SUBMITTED"].includes(
                  task.status
                ) && (
                  <div className="flex flex-wrap gap-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        setActiveTask(task);
                        setProgressOpen(true);
                      }}
                    >
                      <Wrench className="h-3.5 w-3.5" />
                      Log Progress
                    </Button>
                    <Button
                      size="sm"
                      variant="secondary"
                      onClick={() => {
                        setActiveTask(task);
                        setResolutionOpen(true);
                      }}
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Submit Resolution
                    </Button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>

      <Modal
        isOpen={progressOpen}
        onClose={() => setProgressOpen(false)}
        title={`Log Progress – ${activeTask?.reference_number || ""}`}
      >
        <form onSubmit={handleProgressSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700">Activity Type</label>
            <select
              value={progressForm.activity_type}
              onChange={(e) =>
                setProgressForm((p) => ({ ...p, activity_type: e.target.value }))
              }
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="SITE_VISIT">Site Visit</option>
              <option value="INVESTIGATION_NOTE">Investigation Note</option>
              <option value="PROGRESS_UPDATE">Progress Update</option>
              <option value="COMPLETION_PREP">Completion Preparation</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Update Status</label>
            <select
              value={progressForm.new_status}
              onChange={(e) => setProgressForm((p) => ({ ...p, new_status: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="UNDER_INVESTIGATION">Under Investigation</option>
              <option value="IN_PROGRESS">In Progress</option>
              <option value="ON_HOLD">On Hold</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Notes *</label>
            <textarea
              required
              rows={3}
              value={progressForm.notes}
              onChange={(e) => setProgressForm((p) => ({ ...p, notes: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setProgressOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Save Update
            </Button>
          </div>
        </form>
      </Modal>

      <Modal
        isOpen={resolutionOpen}
        onClose={() => setResolutionOpen(false)}
        title={`Submit Resolution – ${activeTask?.reference_number || ""}`}
      >
        <form onSubmit={handleResolutionSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700">
              Resolution Description *
            </label>
            <textarea
              required
              rows={3}
              value={resolutionForm.resolution_description}
              onChange={(e) =>
                setResolutionForm((p) => ({ ...p, resolution_description: e.target.value }))
              }
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Work Completed At</label>
            <input
              type="datetime-local"
              required
              value={resolutionForm.work_completed_at}
              onChange={(e) =>
                setResolutionForm((p) => ({ ...p, work_completed_at: e.target.value }))
              }
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Additional Observations</label>
            <textarea
              rows={2}
              value={resolutionForm.observations}
              onChange={(e) =>
                setResolutionForm((p) => ({ ...p, observations: e.target.value }))
              }
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">
              After-Work Evidence Photos
            </label>
            <input
              type="file"
              multiple
              accept="image/jpeg,image/png,image/webp,application/pdf"
              onChange={(e) => setEvidenceFiles(Array.from(e.target.files || []))}
              className="mt-1 text-xs text-slate-600"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setResolutionOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" variant="secondary" loading={submitting}>
              <ClipboardCheck className="h-4 w-4" />
              Submit for Approval
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
