import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { CheckCheck } from "lucide-react";
import { useToast } from "../contexts/ToastContext";
import { notificationService } from "../services/notificationService";
import { Breadcrumbs } from "../components/ui/Breadcrumbs";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { LoadingSpinner } from "../components/ui/LoadingSpinner";
import { EmptyState } from "../components/ui/EmptyState";

export function NotificationsPage() {
  const { toast } = useToast();
  const [notifications, setNotifications] = useState([]);
  const [prefs, setPrefs] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [nRes, pRes] = await Promise.all([
        notificationService.list(),
        notificationService.getPreferences(),
      ]);
      setNotifications(nRes.results || nRes);
      setPrefs(pRes);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleMarkRead = async (id) => {
    await notificationService.markRead(id);
    await loadData();
  };

  const handleMarkAllRead = async () => {
    await notificationService.markAllRead();
    toast.success("All notifications marked as read.");
    await loadData();
  };

  const togglePref = async (key) => {
    const updated = await notificationService.updatePreferences({ [key]: !prefs[key] });
    setPrefs(updated);
    toast.success("Notification preferences updated.");
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <Breadcrumbs items={[{ label: "Notifications" }]} />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card
          title="Notification Inbox"
          className="lg:col-span-2"
          actions={
            <Button size="sm" variant="outline" onClick={handleMarkAllRead}>
              <CheckCheck className="h-4 w-4" />
              Mark All Read
            </Button>
          }
        >
          {notifications.length === 0 ? (
            <EmptyState title="No notifications" description="You are all caught up." />
          ) : (
            <div className="divide-y divide-slate-100">
              {notifications.map((n) => (
                <div
                  key={n.id}
                  className={`flex items-start justify-between gap-4 py-3 ${
                    n.is_read ? "opacity-75" : "bg-slate-50/80 px-2 rounded"
                  }`}
                >
                  <div>
                    <div className="flex items-center gap-2">
                      {!n.is_read && <span className="h-2 w-2 rounded-full bg-civic-navy" />}
                      <p className="text-sm font-semibold text-slate-900">{n.title}</p>
                    </div>
                    <p className="mt-0.5 text-xs text-slate-600">{n.message}</p>
                    <div className="mt-1 flex items-center gap-3 text-[11px] text-slate-400">
                      <span>{new Date(n.created_at).toLocaleString()}</span>
                      {n.complaint && (
                        <Link
                          to={`/complaints/${n.complaint}`}
                          className="font-medium text-civic-navy hover:underline"
                        >
                          View {n.complaint_reference}
                        </Link>
                      )}
                    </div>
                  </div>
                  {!n.is_read && (
                    <Button size="sm" variant="ghost" onClick={() => handleMarkRead(n.id)}>
                      Mark read
                    </Button>
                  )}
                </div>
              ))}
            </div>
          )}
        </Card>

        {prefs && (
          <Card title="Delivery Preferences" subtitle="Manage notification channels">
            <div className="space-y-3 text-sm">
              {[
                { key: "in_app_enabled", label: "In-App Notifications" },
                { key: "email_enabled", label: "Email Notifications" },
                { key: "sms_enabled", label: "SMS Alerts (Requires Provider)" },
                { key: "status_update_alerts", label: "Status Update Alerts" },
                { key: "assignment_alerts", label: "Assignment Alerts" },
                { key: "escalation_alerts", label: "SLA Escalation Alerts" },
              ].map((item) => (
                <label key={item.key} className="flex items-center justify-between py-1">
                  <span className="text-slate-700">{item.label}</span>
                  <input
                    type="checkbox"
                    checked={Boolean(prefs[item.key])}
                    onChange={() => togglePref(item.key)}
                    className="h-4 w-4 rounded border-slate-300 text-civic-navy"
                  />
                </label>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
