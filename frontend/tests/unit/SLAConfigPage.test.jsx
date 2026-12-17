import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { SLAConfigPage } from "../../src/pages/SLAConfigPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));
vi.mock("../../src/services/escalationService", () => ({
  escalationService: {
    policies: vi.fn().mockResolvedValue([
      { id: 1, name: "Default HIGH SLA", priority: "HIGH", target_hours: 48, target_type: "CALENDAR_HOURS" },
    ]),
    events: vi.fn().mockResolvedValue([]),
  },
}));

describe("SLAConfigPage", () => {
  it("renders SLA policies table and action buttons", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <SLAConfigPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("Default HIGH SLA")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Run SLA Breach Check/i })).toBeInTheDocument();
  });
});
