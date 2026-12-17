import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { DashboardLayout } from "../../src/layouts/DashboardLayout";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({
    user: { id: 1, full_name: "Citizen One", role_code: "CITIZEN" },
    logout: vi.fn(),
  }),
}));
vi.mock("../../src/services/notificationService", () => ({
  notificationService: { unreadCount: vi.fn().mockResolvedValue({ unread_count: 2 }) },
}));

describe("DashboardLayout RBAC navigation", () => {
  it("shows citizen links and hides admin-only links", async () => {
    render(
      <MemoryRouter>
        <DashboardLayout>
          <div>Main Body</div>
        </DashboardLayout>
      </MemoryRouter>
    );
    expect(screen.getByText("Submit Grievance")).toBeInTheDocument();
    expect(screen.queryByText("Audit Logs")).not.toBeInTheDocument();
    expect(screen.queryByText("User Management")).not.toBeInTheDocument();
  });
});
