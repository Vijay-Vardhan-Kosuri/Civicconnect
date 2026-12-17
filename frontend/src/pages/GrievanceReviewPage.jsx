import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Scale } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { complaintService } from "../services/complaintService";
import { feedbackService } from "../services/feedbackService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { StatusBadge } from "../components/ui/Badge";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";

export function GrievanceReviewPage() {
  const { toast } = useToast();
  const [complaints, setComplaints] = useState([]);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [reviewModal, setReviewModal] = useState(false);
  const [selectedComplaint, setSelectedComplaint] = useState(null);
  const [form, setForm] = useState({
    decision: "UPHELD",
    findings: "",
    recommended_action: "",
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [cRes, rRes] = await Promise.all([
        complaintService.list(),
        feedbackService.reviews(),
      ]);
      setComplaints(cRes.results || cRes);
      setReviews(rRes.results || rRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleRecordReview = async (e) => {
    e.preventDefault();
    try {
      await feedbackService.submitReview({
        complaint: selectedComplaint.id,
        ...form,
      });
      toast.success("Grievance review decision recorded.");
      setReviewModal(false);
      setForm({ decision: "UPHELD", findings: "", recommended_action: "" });
      await loadData();
    } catch (err) {
      toast.error(extractApiError(err));
    }
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: "Grievance Reviews" }]} />

      <Card
        title="Cases Eligible for Independent Review"
        subtitle="Rejected, escalated, or disputed complaints assigned for ombudsman review."
      >
        <div className="space-y-3">
          {complaints.map((c) => (
            <div
              key={c.id}
              className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-4"
            >
              <div>
                <div className="flex items-center gap-2">
                  <Link
                    to={`/complaints/${c.id}`}
                    className="font-mono text-xs font-bold text-civic-navy hover:underline"
                  >
                    {c.reference_number}
                  </Link>
                  <StatusBadge status={c.status} />
                </div>
                <p className="mt-1 text-sm font-medium text-slate-900">{c.title}</p>
              </div>
              <Button
                size="sm"
                onClick={() => {
                  setSelectedComplaint(c);
                  setReviewModal(true);
                }}
              >
                <Scale className="h-3.5 w-3.5" />
                Record Review
              </Button>
            </div>
          ))}
        </div>
      </Card>

      <Card title="Recorded Review Decisions">
        <div className="space-y-3">
          {reviews.map((r) => (
            <div key={r.id} className="rounded-md border border-slate-200 p-3 text-sm">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-bold text-civic-navy">
                  {r.complaint_reference}
                </span>
                <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-medium">
                  {r.decision}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-700">{r.findings}</p>
              {r.recommended_action && (
                <p className="mt-1 text-xs text-slate-500">Action: {r.recommended_action}</p>
              )}
            </div>
          ))}
        </div>
      </Card>

      <Modal
        isOpen={reviewModal}
        onClose={() => setReviewModal(false)}
        title={`Review Decision – ${selectedComplaint?.reference_number || ""}`}
      >
        <form onSubmit={handleRecordReview} className="space-y-3">
          <div>
            <label className="block text-xs font-medium text-slate-700">Decision</label>
            <select
              value={form.decision}
              onChange={(e) => setForm((p) => ({ ...p, decision: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="UPHELD">Original Decision Upheld</option>
              <option value="REOPEN_RECOMMENDED">Reopen Recommended</option>
              <option value="CORRECTIVE_ACTION">Corrective Action Ordered</option>
              <option value="FORWARDED_INVESTIGATION">Forwarded for Further Investigation</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Findings *</label>
            <textarea
              required
              rows={3}
              value={form.findings}
              onChange={(e) => setForm((p) => ({ ...p, findings: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700">Recommended Action</label>
            <textarea
              rows={2}
              value={form.recommended_action}
              onChange={(e) => setForm((p) => ({ ...p, recommended_action: e.target.value }))}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setReviewModal(false)}>
              Cancel
            </Button>
            <Button type="submit">Submit Decision</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
