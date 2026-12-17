import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusTimeline } from "../../src/components/complaints/StatusTimeline";

describe("StatusTimeline", () => {
  it("renders empty message when no history", () => {
    render(<StatusTimeline history={[]} />);
    expect(screen.getByText(/No status history/i)).toBeInTheDocument();
  });

  it("renders status transitions chronologically", () => {
    render(
      <StatusTimeline
        history={[
          { id: 1, to_status: "SUBMITTED", notes: "Submitted", created_at: "2026-12-16T10:00:00Z" },
          { id: 2, from_status: "SUBMITTED", to_status: "VERIFIED", notes: "Verified", changed_by_name: "Admin", created_at: "2026-12-16T11:00:00Z" },
        ]}
      />
    );
    expect(screen.getAllByText("Submitted").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("Verified").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Updated by Admin/)).toBeInTheDocument();
  });
});
