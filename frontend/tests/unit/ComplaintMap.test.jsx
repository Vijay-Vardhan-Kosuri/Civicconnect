import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { ComplaintLocationPicker, ComplaintMapOverview } from "../../src/components/complaints/ComplaintMap";

describe("ComplaintMap components", () => {
  it("renders ComplaintLocationPicker and ComplaintMapOverview", () => {
    render(<ComplaintLocationPicker latitude={19.076} longitude={72.8777} />);
    expect(screen.getByTestId("leaflet-map")).toBeInTheDocument();
    expect(screen.getByTestId("leaflet-marker")).toBeInTheDocument();

    render(
      <ComplaintMapOverview
        markers={[
          { id: 1, reference_number: "CC-2026-000001", title: "Leak", status: "SUBMITTED", latitude: 19.08, longitude: 72.88 },
        ]}
      />
    );
    expect(screen.getAllByTestId("leaflet-map")).toHaveLength(2);
  });
});
