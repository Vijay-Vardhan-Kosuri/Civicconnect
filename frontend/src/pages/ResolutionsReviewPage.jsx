import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Check, X } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { extractApiError } from "../api/client";
import { fieldOpsService } from "../services/fieldOpsService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { EmptyState } from "../components/ui/EmptyState";

export function ResolutionsReviewPage() {
  const { toast } = useToast();
  const [resolutions, setResolutions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [processingId, setProcessingId] = useState(null);

  const loadResolutions = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fieldOpsService.resolutions();
      setResolutions(res.results || res);
    } catch {
      setResolutions([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadResolutions();
  }, [loadResolutions]);

  const handleApprove = async (id) => {
    setProcessingId(id);
    try {
      await fieldOpsService.approveResolution(id, "Approved by department administrator.");
      toast.success("Resolution approved and complaint marked Resolved.");
      await loadResolutions();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setProcessingId(null);
    }
  };

  const handleReject = async (id) => {
    setProcessingId(id);
    try {
      await fieldOpsService.rejectResolution(id, "Insufficient evidence; please revisit site.");
      toast.warning("Resolution returned to field officer.");
      await loadResolutions();
    } catch (err) {
      toast.error(extractApiError(err));
    } finally {
      setProcessingId(null);
    }
  };

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "Resolution Approvals" }]} />
      <Card
        title="Submitted Resolutions"
        subtitle="Review field officer completion reports before closing citizen grievances."
      >
        {loading ? (
          <LoadingSpinner />
        ) : resolutions.length === 0 ? (
          <EmptyState title="No resolution submissions" description="All submissions have been processed." />
        ) : (
          <div className="space-y-3">
            {resolutions.map((r) => (
              <div
                key={r.id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-slate-200 p-4"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <Link
                      to={`/complaints/${r.complaint}`}
                      className="font-mono text-xs font-bold text-civic-navy hover:underline"
                    >
                      {r.complaint_reference}
                    </Link>
                    <span className="rounded bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700">
                      {r.approval_status}
                    </span>
                  </div>
                  <p className="text-sm text-slate-800">{r.resolution_description}</p>
                  <p className="text-xs text-slate-500">
                    Submitted by {r.submitted_by_name} on{" "}
                    {new Date(r.created_at).toLocaleString()}
                  </p>
                </div>

                {r.approval_status === "PENDING" && (
                  <div className="flex gap-2">
                    <Button
                      size="sm"
                      variant="secondary"
                      loading={processingId === r.id}
                      onClick={() => handleApprove(r.id)}
                    >
                      <Check className="h-3.5 w-3.5" />
                      Approve
                    </Button>
                    <Button
                      size="sm"
                      variant="danger"
                      loading={processingId === r.id}
                      onClick={() => handleReject(r.id)}
                    >
                      <X className="h-3.5 w-3.5" />
                      Return
                    </Button>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
