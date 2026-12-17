import React, { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  AlertTriangle,
  CheckCircle2,
  MapPin,
  MessageSquarePlus,
  RotateCcw,
  Star,
  UserPlus,
  XCircle,
} from "lucide-react";
import { useAuth } from "../contexts/AuthContext";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { ROLES } from "../constants/roles";
import { complaintService } from "../services/complaintService";
import { departmentService } from "../services/departmentService";
import { assignmentService } from "../services/assignmentService";
import { feedbackService } from "../services/feedbackService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { StatusBadge, PriorityBadge } from "../components/ui/Badge";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { StatusTimeline } from "../components/complaints/StatusTimeline";
import { ComplaintLocationPicker } from "../components/complaints/ComplaintMap";

export function ComplaintDetailPage() {
  const { id } = useParams();
  const { user, hasRole } = useAuth();
  const { toast } = useToast();

  const [complaint, setComplaint] = useState(null);
  const [loading, setLoading] = useState(true);
  const [departments, setDepartments] = useState([]);
  const [officers, setOfficers] = useState([]);

  // Modal states
  const [assignOpen, setAssignOpen] = useState(false);
  const [assignForm, setAssignForm] = useState({ department: "", field_officer: "", comments: "" });
  const [rejectOpen, setRejectOpen] = useState(false);
  const [rejectReason, setRejectReason] = useState("");
  const [infoOpen, setInfoOpen] = useState(false);
  const [infoMessage, setInfoMessage] = useState("");
  const [reopenOpen, setReopenOpen] = useState(false);
  const [reopenReason, setReopenReason] = useState("");
  const [feedbackOpen, setFeedbackOpen] = useState(false);
  const [feedbackForm, setFeedbackForm] = useState({
    resolution_rating: 5,
    satisfaction_rating: 5,
    officer_professionalism_rating: 5,
    resolution_quality: "EXCELLENT",
    comments: "",
    is_disputed: false,
    dispute_reason: "",
  });
  const [submitting, setSubmitting] = useState(false);

  const loadComplaint = useCallback(async () => {
    setLoading(true);
    try {
      const data = await complaintService.get(id);
      setComplaint(data);
      setAssignForm((prev) => ({
        ...prev,
        department: data.department ? String(data.department) : "",
      }));
    } catch (err) {
      toast.error(extractApiError(err, "Failed to load complaint details."));
    } finally {
      setLoading(false);
    }
  }, [id, toast]);

  useEffect(() => {
    loadComplaint();
  }, [loadComplaint]);

  useEffect(() => {
    if (hasRole(ROLES.DEPARTMENT_ADMIN, ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN)) {
      departmentService
        .list()
        .then((res) => setDepartments(res.results || res))
        .catch(() => {});
    }
  }, [hasRole]);

  useEffect(() => {
    if (!assignForm.department) {
      setOfficers([]);
      return;
    }
    departmentService
      .officers(assignForm.department)
      .then((res) => setOfficers(res || []))
      .catch(() => setOfficers([]));
  }, [assignForm.department]);

  const handleVerify = async () => {
    setSubmitting(true);
    try {
      await complaintService.verify(id, { notes: "Verified for departmental action." });
      toast.success("Complaint verified.");
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleReject = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await complaintService.reject(id, rejectReason);
      toast.success("Complaint rejected.");
      setRejectOpen(false);
      setRejectReason("");
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleRequestInfo = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await complaintService.requestInfo(id, infoMessage);
      toast.success("Information request sent to citizen.");
      setInfoOpen(false);
      setInfoMessage("");
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleAssign = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await assignmentService.assign({
        complaint: Number(id),
        department: Number(assignForm.department),
        field_officer: assignForm.field_officer ? Number(assignForm.field_officer) : null,
        comments: assignForm.comments,
      });
      toast.success("Complaint assigned successfully.");
      setAssignOpen(false);
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleReopen = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await complaintService.reopen(id, reopenReason);
      toast.success("Complaint reopened.");
      setReopenOpen(false);
      setReopenReason("");
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleEscalate = async () => {
    setSubmitting(true);
    try {
      await complaintService.escalate(id, "Manual escalation requested by administrator.");
      toast.warning("Complaint escalated.");
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleFeedbackSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await feedbackService.submit({
        complaint: Number(id),
        ...feedbackForm,
      });
      toast.success("Thank you for your feedback!");
      setFeedbackOpen(false);
      await loadComplaint();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <LoadingSpinner label="Loading grievance record..." />;
  if (!complaint) return <p className="text-sm text-slate-500">Complaint not found.</p>;

  const isAdmin = hasRole(ROLES.DEPARTMENT_ADMIN, ROLES.MUNICIPAL_ADMIN, ROLES.SUPER_ADMIN);
  const isOwnerCitizen = hasRole(ROLES.CITIZEN) && complaint.citizen === user?.id;
  const canVerify =
    isAdmin &&
    ["SUBMITTED", "ACKNOWLEDGED", "UNDER_VERIFICATION", "REOPENED"].includes(complaint.status);
  const canAssign =
    isAdmin &&
    !["RESOLVED", "CLOSED", "REJECTED"].includes(complaint.status);
  const canReopen =
    (isOwnerCitizen || isAdmin) &&
    ["RESOLVED", "CLOSED", "REJECTED"].includes(complaint.status);
  const canFeedback =
    isOwnerCitizen &&
    ["RESOLVED", "CLOSED"].includes(complaint.status) &&
    !complaint.has_feedback;

  return (
    <div className="space-y-5">
      <Breadcrumbs
        items={[
          { label: "Complaints", to: "/complaints" },
          { label: complaint.reference_number },
        ]}
      />

      {/* Header & Action Bar */}
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
        <div>
          <div className="flex flex-wrap items-center gap-2.5">
            <span className="font-mono text-sm font-bold text-civic-navy">
              {complaint.reference_number}
            </span>
            <StatusBadge status={complaint.status} />
            <PriorityBadge priority={complaint.priority} />
            {complaint.is_overdue && (
              <span className="rounded bg-red-100 px-2 py-0.5 text-xs font-bold text-red-800">
                SLA OVERDUE (L{complaint.escalation_level})
              </span>
            )}
          </div>
          <h1 className="mt-2 text-xl font-bold text-slate-900">{complaint.title}</h1>
          <p className="mt-1 text-xs text-slate-500">
            Submitted on {new Date(complaint.created_at).toLocaleString()} •{" "}
            {complaint.municipality_name} / Ward {complaint.ward_number} ({complaint.ward_name})
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {canVerify && (
            <Button variant="secondary" size="sm" onClick={handleVerify} loading={submitting}>
              <CheckCircle2 className="h-4 w-4" />
              Verify
            </Button>
          )}
          {canAssign && (
            <Button size="sm" onClick={() => setAssignOpen(true)}>
              <UserPlus className="h-4 w-4" />
              {complaint.assigned_officer ? "Reassign Officer" : "Assign Officer"}
            </Button>
          )}
          {isAdmin && !["RESOLVED", "CLOSED", "REJECTED"].includes(complaint.status) && (
            <>
              <Button variant="outline" size="sm" onClick={() => setInfoOpen(true)}>
                <MessageSquarePlus className="h-4 w-4" />
                Request Info
              </Button>
              <Button variant="warning" size="sm" onClick={handleEscalate} loading={submitting}>
                <AlertTriangle className="h-4 w-4" />
                Escalate
              </Button>
              <Button variant="danger" size="sm" onClick={() => setRejectOpen(true)}>
                <XCircle className="h-4 w-4" />
                Reject
              </Button>
            </>
          )}
          {canReopen && (
            <Button variant="outline" size="sm" onClick={() => setReopenOpen(true)}>
              <RotateCcw className="h-4 w-4" />
              Reopen
            </Button>
          )}
          {canFeedback && (
            <Button variant="secondary" size="sm" onClick={() => setFeedbackOpen(true)}>
              <Star className="h-4 w-4" />
              Submit Feedback
            </Button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <Card title="Grievance Details">
            <p className="whitespace-pre-line text-sm text-slate-700">{complaint.description}</p>
            <dl className="mt-5 grid grid-cols-1 gap-4 border-t border-slate-100 pt-4 text-xs sm:grid-cols-2">
              <div>
                <dt className="text-slate-500">Category</dt>
                <dd className="mt-0.5 font-medium text-slate-900">{complaint.category_name}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Assigned Department</dt>
                <dd className="mt-0.5 font-medium text-slate-900">
                  {complaint.department_name || "Pending Assignment"}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Assigned Field Officer</dt>
                <dd className="mt-0.5 font-medium text-slate-900">
                  {complaint.assigned_officer_name || "Unassigned"}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Expected Resolution (SLA)</dt>
                <dd className="mt-0.5 font-medium text-slate-900">
                  {complaint.expected_resolution_at
                    ? new Date(complaint.expected_resolution_at).toLocaleString()
                    : "Not set"}
                </dd>
              </div>
              <div>
                <dt className="text-slate-500">Exact Location</dt>
                <dd className="mt-0.5 font-medium text-slate-900">{complaint.exact_location}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Address</dt>
                <dd className="mt-0.5 font-medium text-slate-900">{complaint.address}</dd>
              </div>
            </dl>
          </Card>

          {complaint.latitude && complaint.longitude && (
            <Card
              title="Complaint Location"
              subtitle={`Coordinates: ${complaint.latitude}, ${complaint.longitude}`}
              actions={<MapPin className="h-4 w-4 text-civic-navy" />}
            >
              <ComplaintLocationPicker
                latitude={complaint.latitude}
                longitude={complaint.longitude}
                height="240px"
              />
            </Card>
          )}

          {complaint.attachments && complaint.attachments.length > 0 && (
            <Card title="Evidence & Attachments">
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                {complaint.attachments.map((att) => (
                  <a
                    key={att.id}
                    href={att.file}
                    target="_blank"
                    rel="noreferrer"
                    className="flex items-center justify-between rounded-md border border-slate-200 p-3 text-xs hover:bg-slate-50"
                  >
                    <div>
                      <p className="font-medium text-slate-900">{att.original_filename}</p>
                      <p className="text-slate-500">{att.attachment_type.replace(/_/g, " ")}</p>
                    </div>
                    <span className="font-medium text-civic-navy">View</span>
                  </a>
                ))}
              </div>
            </Card>
          )}
        </div>

        <Card title="Progress Timeline">
          <StatusTimeline history={complaint.status_history} />
        </Card>
      </div>

      {/* Assign Modal */}
      <Modal isOpen={assignOpen} onClose={() => setAssignOpen(false)} title="Assign Field Officer">
        <form onSubmit={handleAssign} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700">Department</label>
            <select
              required
              value={assignForm.department}
              onChange={(e) =>
                setAssignForm((p) => ({ ...p, department: e.target.value, field_officer: "" }))
              }
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="">Select Department</option>
              {departments.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Field Officer</label>
            <select
              required
              value={assignForm.field_officer}
              onChange={(e) => setAssignForm((p) => ({ ...p, field_officer: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="">Select Field Officer</option>
              {officers.map((o) => (
                <option key={o.id} value={o.id}>
                  {o.full_name} ({o.active_assignments ?? 0} active)
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Assignment Notes</label>
            <textarea
              rows={3}
              value={assignForm.comments}
              onChange={(e) => setAssignForm((p) => ({ ...p, comments: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setAssignOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Confirm Assignment
            </Button>
          </div>
        </form>
      </Modal>

      {/* Reject Modal */}
      <Modal isOpen={rejectOpen} onClose={() => setRejectOpen(false)} title="Reject Complaint">
        <form onSubmit={handleReject} className="space-y-4">
          <label className="block text-xs font-medium text-slate-700">Rejection Reason *</label>
          <textarea
            required
            rows={3}
            value={rejectReason}
            onChange={(e) => setRejectReason(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setRejectOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" variant="danger" loading={submitting}>
              Reject Complaint
            </Button>
          </div>
        </form>
      </Modal>

      {/* Request Info Modal */}
      <Modal isOpen={infoOpen} onClose={() => setInfoOpen(false)} title="Request Additional Information">
        <form onSubmit={handleRequestInfo} className="space-y-4">
          <label className="block text-xs font-medium text-slate-700">Message to Citizen *</label>
          <textarea
            required
            rows={3}
            value={infoMessage}
            onChange={(e) => setInfoMessage(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setInfoOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Send Request
            </Button>
          </div>
        </form>
      </Modal>

      {/* Reopen Modal */}
      <Modal isOpen={reopenOpen} onClose={() => setReopenOpen(false)} title="Reopen Complaint">
        <form onSubmit={handleReopen} className="space-y-4">
          <label className="block text-xs font-medium text-slate-700">Reason for Reopening *</label>
          <textarea
            required
            rows={3}
            value={reopenReason}
            onChange={(e) => setReopenReason(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setReopenOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Reopen Complaint
            </Button>
          </div>
        </form>
      </Modal>

      {/* Feedback Modal */}
      <Modal isOpen={feedbackOpen} onClose={() => setFeedbackOpen(false)} title="Resolution Feedback">
        <form onSubmit={handleFeedbackSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700">Resolution Rating (1-5)</label>
              <input
                type="number"
                min={1}
                max={5}
                value={feedbackForm.resolution_rating}
                onChange={(e) =>
                  setFeedbackForm((p) => ({ ...p, resolution_rating: Number(e.target.value) }))
                }
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700">Satisfaction (1-5)</label>
              <input
                type="number"
                min={1}
                max={5}
                value={feedbackForm.satisfaction_rating}
                onChange={(e) =>
                  setFeedbackForm((p) => ({ ...p, satisfaction_rating: Number(e.target.value) }))
                }
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Resolution Quality</label>
            <select
              value={feedbackForm.resolution_quality}
              onChange={(e) =>
                setFeedbackForm((p) => ({ ...p, resolution_quality: e.target.value }))
              }
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="EXCELLENT">Excellent</option>
              <option value="GOOD">Good</option>
              <option value="AVERAGE">Average</option>
              <option value="POOR">Poor</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Comments</label>
            <textarea
              rows={3}
              value={feedbackForm.comments}
              onChange={(e) => setFeedbackForm((p) => ({ ...p, comments: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <label className="flex items-center gap-2 text-xs text-slate-700">
            <input
              type="checkbox"
              checked={feedbackForm.is_disputed}
              onChange={(e) =>
                setFeedbackForm((p) => ({ ...p, is_disputed: e.target.checked }))
              }
            />
            Raise a dispute (issue was not resolved satisfactorily)
          </label>
          {feedbackForm.is_disputed && (
            <div>
              <label className="block text-xs font-medium text-slate-700">Dispute Reason *</label>
              <textarea
                required
                rows={2}
                value={feedbackForm.dispute_reason}
                onChange={(e) =>
                  setFeedbackForm((p) => ({ ...p, dispute_reason: e.target.value }))
                }
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
          )}
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setFeedbackOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" variant="secondary" loading={submitting}>
              Submit Feedback
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
