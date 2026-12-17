import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { LocationsPage } from "../../src/pages/LocationsPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/locationService", () => ({
  locationService: {
    municipalities: vi.fn().mockResolvedValue([{ id: 1, code: "METRO-N", name: "North Metro", state: "MH", ward_count: 4 }]),
    wards: vi.fn().mockResolvedValue([{ id: 1, ward_number: "W-01", name: "Gandhi Nagar", municipality_name: "North Metro", postal_code: "400001" }]),
  },
}));

describe("LocationsPage", () => {
  it("renders municipalities and wards tables", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <LocationsPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("METRO-N")).toBeInTheDocument();
    expect(screen.getByText("Gandhi Nagar")).toBeInTheDocument();
  });
});
