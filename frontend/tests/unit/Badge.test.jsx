import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusBadge, PriorityBadge } from "../../src/components/ui/Badge";

describe("Badge components", () => {
  it("renders formatted status label", () => {
    render(<StatusBadge status="UNDER_VERIFICATION" />);
    expect(screen.getByText("Under Verification")).toBeInTheDocument();
  });

  it("renders priority badge", () => {
    render(<PriorityBadge priority="CRITICAL" />);
    expect(screen.getByText("CRITICAL")).toBeInTheDocument();
  });
});
