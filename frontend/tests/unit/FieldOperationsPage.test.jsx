import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { FieldOperationsPage } from "../../src/pages/FieldOperationsPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/fieldOpsService", () => ({
  fieldOpsService: {
    tasks: vi.fn().mockResolvedValue([
      {
        id: 7,
        reference_number: "CC-2026-000007",
        title: "Repair water valve",
        priority: "CRITICAL",
        status: "ASSIGNED",
        exact_location: "Cross Street",
        ward_number: "W-01",
        ward_name: "Gandhi Nagar",
      },
    ]),
  },
}));

describe("FieldOperationsPage", () => {
  it("renders assigned tasks with Log Progress and Submit Resolution buttons", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <FieldOperationsPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("CC-2026-000007")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Log Progress/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Submit Resolution/i })).toBeInTheDocument();
  });
});
