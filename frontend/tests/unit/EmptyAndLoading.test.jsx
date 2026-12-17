import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { EmptyState } from "../../src/components/ui/EmptyState";
import { LoadingSpinner } from "../../src/components/ui/LoadingSpinner";

describe("EmptyState and LoadingSpinner", () => {
  it("renders EmptyState title and description", () => {
    render(<EmptyState title="No grievances" description="Submit one to start." />);
    expect(screen.getByText("No grievances")).toBeInTheDocument();
    expect(screen.getByText("Submit one to start.")).toBeInTheDocument();
  });

  it("renders LoadingSpinner status role", () => {
    render(<LoadingSpinner label="Fetching records..." />);
    expect(screen.getByRole("status")).toHaveTextContent("Fetching records...");
  });
});
