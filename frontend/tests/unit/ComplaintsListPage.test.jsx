import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { ComplaintsListPage } from "../../src/pages/ComplaintsListPage";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({ hasRole: () => true }),
}));
vi.mock("../../src/services/complaintService", () => ({
  complaintService: {
    categories: vi.fn().mockResolvedValue([{ id: 1, name: "Road Damage" }]),
    list: vi.fn().mockResolvedValue({
      count: 1,
      total_pages: 1,
      results: [
        {
          id: 1,
          reference_number: "CC-2026-000001",
          title: "Broken Streetlight",
          category_name: "Streetlight Failure",
          ward_name: "Gandhi Nagar",
          priority: "MEDIUM",
          status: "SUBMITTED",
          created_at: "2026-12-16T10:00:00Z",
        },
      ],
    }),
  },
}));

describe("ComplaintsListPage", () => {
  it("renders complaint table rows and filter controls", async () => {
    render(
      <MemoryRouter>
        <ComplaintsListPage />
      </MemoryRouter>
    );
    expect(await screen.findByText("CC-2026-000001")).toBeInTheDocument();
    expect(screen.getByText("Broken Streetlight")).toBeInTheDocument();
    expect(screen.getByLabelText("Filter by status")).toBeInTheDocument();
  });
});
