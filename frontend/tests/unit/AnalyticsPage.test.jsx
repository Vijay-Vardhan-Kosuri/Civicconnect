import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { AnalyticsPage } from "../../src/pages/AnalyticsPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/analyticsService", () => ({
  analyticsService: {
    overview: vi.fn().mockResolvedValue({
      total_complaints: 10,
      resolved_complaints: 8,
      resolution_rate: 80,
      sla_compliance_percentage: 90,
      average_resolution_hours: 24.5,
    }),
    departments: vi.fn().mockResolvedValue([]),
    categories: vi.fn().mockResolvedValue([]),
    trends: vi.fn().mockResolvedValue([]),
  },
}));

describe("AnalyticsPage", () => {
  it("renders overview stats and CSV/Excel/PDF export buttons", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <AnalyticsPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("80%")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /CSV/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Excel/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /PDF/i })).toBeInTheDocument();
  });
});
