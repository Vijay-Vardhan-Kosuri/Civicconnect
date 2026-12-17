import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { GrievanceReviewPage } from "../../src/pages/GrievanceReviewPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/complaintService", () => ({
  complaintService: {
    list: vi.fn().mockResolvedValue([
      { id: 3, reference_number: "CC-2026-000003", title: "Disputed Drain", status: "REJECTED" },
    ]),
  },
}));
vi.mock("../../src/services/feedbackService", () => ({
  feedbackService: { reviews: vi.fn().mockResolvedValue([]) },
}));

describe("GrievanceReviewPage", () => {
  it("renders cases eligible for review", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <GrievanceReviewPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("CC-2026-000003")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Record Review/i })).toBeInTheDocument();
  });
});
