import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { ResolutionsReviewPage } from "../../src/pages/ResolutionsReviewPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/fieldOpsService", () => ({
  fieldOpsService: {
    resolutions: vi.fn().mockResolvedValue([
      {
        id: 1,
        complaint: 7,
        complaint_reference: "CC-2026-000007",
        approval_status: "PENDING",
        resolution_description: "Replaced broken valve.",
        submitted_by_name: "Ramesh Nair",
        created_at: "2026-12-16T12:00:00Z",
      },
    ]),
  },
}));

describe("ResolutionsReviewPage", () => {
  it("renders pending resolution with Approve and Return buttons", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <ResolutionsReviewPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("Replaced broken valve.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Approve/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Return/i })).toBeInTheDocument();
  });
});
