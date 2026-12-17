import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { ComplaintDetailPage } from "../../src/pages/ComplaintDetailPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({
    user: { id: 2, role_code: "DEPARTMENT_ADMIN" },
    hasRole: (...roles) => roles.includes("DEPARTMENT_ADMIN"),
  }),
}));
vi.mock("../../src/services/complaintService", () => ({
  complaintService: {
    get: vi.fn().mockResolvedValue({
      id: 5,
      reference_number: "CC-2026-000005",
      title: "Drainage Overflow",
      description: "Blocked storm drain.",
      status: "SUBMITTED",
      priority: "HIGH",
      category_name: "Drainage Problems",
      municipality_name: "North Metro",
      ward_number: "W-01",
      ward_name: "Gandhi Nagar",
      exact_location: "Main Road",
      address: "10 Main Road",
      created_at: "2026-12-16T09:00:00Z",
      status_history: [],
      attachments: [],
    }),
  },
}));
vi.mock("../../src/services/departmentService", () => ({
  departmentService: { list: vi.fn().mockResolvedValue([]), officers: vi.fn().mockResolvedValue([]) },
}));

describe("ComplaintDetailPage", () => {
  it("renders complaint details and admin action buttons", async () => {
    render(
      <ToastProvider>
        <MemoryRouter initialEntries={["/complaints/5"]}>
          <Routes>
            <Route path="/complaints/:id" element={<ComplaintDetailPage />} />
          </Routes>
        </MemoryRouter>
      </ToastProvider>
    );
    const refs = await screen.findAllByText("CC-2026-000005");
    expect(refs.length).toBeGreaterThanOrEqual(1);
    expect(screen.getByRole("button", { name: /Verify/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Assign Officer/i })).toBeInTheDocument();
  });
});
