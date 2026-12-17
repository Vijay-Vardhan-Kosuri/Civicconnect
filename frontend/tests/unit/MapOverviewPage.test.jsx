import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { MapOverviewPage } from "../../src/pages/MapOverviewPage";

vi.mock("../../src/services/complaintService", () => ({
  complaintService: {
    mapMarkers: vi.fn().mockResolvedValue([
      { id: 1, reference_number: "CC-2026-000001", title: "Pothole", status: "SUBMITTED", latitude: 19.08, longitude: 72.88 },
    ]),
  },
}));

describe("MapOverviewPage", () => {
  it("renders geographical map and status filter", async () => {
    render(
      <MemoryRouter>
        <MapOverviewPage />
      </MemoryRouter>
    );
    expect(await screen.findByTestId("leaflet-map")).toBeInTheDocument();
    expect(screen.getByLabelText("Filter map by status")).toBeInTheDocument();
  });
});
