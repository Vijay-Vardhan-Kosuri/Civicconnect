import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { complaintService } from "../services/complaintService";
import { COMPLAINT_STATUSES, formatStatusLabel } from "../constants/statuses";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { ComplaintMapOverview } from "../components/complaints/ComplaintMap";

export function MapOverviewPage() {
  const navigate = useNavigate();
  const [markers, setMarkers] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const params = statusFilter ? { status: statusFilter } : {};
    complaintService
      .mapMarkers(params)
      .then((res) => setMarkers(res || []))
      .catch(() => setMarkers([]))
      .finally(() => setLoading(false));
  }, [statusFilter]);

  return (
    <div className="space-y-4">
      <Breadcrumbs items={[{ label: "Geographical Map" }]} />
      <Card
        title="Geographical Complaint Distribution"
        subtitle={`${markers.length} geo-located grievance(s) shown on OpenStreetMap`}
        actions={
          <select
            aria-label="Filter map by status"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs"
          >
            <option value="">All Statuses</option>
            {COMPLAINT_STATUSES.map((s) => (
              <option key={s} value={s}>
                {formatStatusLabel(s)}
              </option>
            ))}
          </select>
        }
      >
        {loading ? (
          <LoadingSpinner label="Loading map markers..." />
        ) : (
          <ComplaintMapOverview
            markers={markers}
            height="520px"
            onMarkerClick={(id) => navigate(`/complaints/${id}`)}
          />
        )}
      </Card>
    </div>
  );
}
