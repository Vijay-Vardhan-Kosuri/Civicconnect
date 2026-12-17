import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { SubmitComplaintPage } from "../../src/pages/SubmitComplaintPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({ user: { id: 1, municipality: 1, ward: 1, address: "12 Main" } }),
}));
vi.mock("../../src/services/complaintService", () => ({
  complaintService: { categories: vi.fn().mockResolvedValue([{ id: 1, name: "Water Supply", subcategories: [] }]) },
}));
vi.mock("../../src/services/locationService", () => ({
  locationService: {
    municipalities: vi.fn().mockResolvedValue([{ id: 1, name: "North Metro" }]),
    wards: vi.fn().mockResolvedValue([{ id: 1, ward_number: "W-01", name: "Gandhi Nagar" }]),
  },
}));

describe("SubmitComplaintPage", () => {
  it("renders complaint submission form and map picker", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <SubmitComplaintPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("Submit a Civic Grievance")).toBeInTheDocument();
    expect(screen.getByTestId("leaflet-map")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Submit Grievance/i })).toBeInTheDocument();
  });
});
