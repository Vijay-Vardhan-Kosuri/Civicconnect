import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { DashboardPage } from "../../src/pages/DashboardPage";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({
    user: { id: 1, full_name: "Aarav Mehta", role_code: "CITIZEN" },
    hasRole: (r) => r === "CITIZEN",
  }),
}));
vi.mock("../../src/services/analyticsService", () => ({
  analyticsService: {
    citizenDashboard: vi.fn().mockResolvedValue({
      stats: { total_complaints: 4, pending_complaints: 2, resolved_complaints: 2, average_resolution_hours: 18.5 },
      recent_complaints: [
        { id: 10, reference_number: "CC-2026-000010", title: "Road Leak", priority: "HIGH", status: "SUBMITTED", created_at: "2026-12-16T10:00:00Z" },
      ],
    }),
  },
}));

describe("DashboardPage", () => {
  it("renders citizen dashboard statistics and recent complaints", async () => {
    render(
      <MemoryRouter>
        <DashboardPage />
      </MemoryRouter>
    );
    expect(await screen.findByText(/Welcome, Aarav Mehta/i)).toBeInTheDocument();
    expect(screen.getByText("CC-2026-000010")).toBeInTheDocument();
    expect(screen.getByText("18.5h")).toBeInTheDocument();
  });
});
