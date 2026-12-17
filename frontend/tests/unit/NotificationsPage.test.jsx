import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { NotificationsPage } from "../../src/pages/NotificationsPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/notificationService", () => ({
  notificationService: {
    list: vi.fn().mockResolvedValue([
      {
        id: 1,
        title: "Complaint Verified",
        message: "Your road complaint was verified.",
        is_read: false,
        created_at: "2026-12-16T12:00:00Z",
      },
    ]),
    getPreferences: vi.fn().mockResolvedValue({
      in_app_enabled: true,
      email_enabled: true,
      sms_enabled: false,
      status_update_alerts: true,
      assignment_alerts: true,
      escalation_alerts: true,
    }),
  },
}));

describe("NotificationsPage", () => {
  it("renders notification inbox and delivery preferences", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <NotificationsPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("Complaint Verified")).toBeInTheDocument();
    expect(screen.getByText("Delivery Preferences")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Mark All Read/i })).toBeInTheDocument();
  });
});
