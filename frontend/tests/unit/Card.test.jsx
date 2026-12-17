import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { Card, StatCard } from "../../src/components/ui/Card";

describe("Card and StatCard", () => {
  it("renders Card title, subtitle, and children", () => {
    render(
      <Card title="Complaints" subtitle="Active queue">
        <p>Table Content</p>
      </Card>
    );
    expect(screen.getByText("Complaints")).toBeInTheDocument();
    expect(screen.getByText("Active queue")).toBeInTheDocument();
    expect(screen.getByText("Table Content")).toBeInTheDocument();
  });

  it("renders StatCard value and hint", () => {
    render(<StatCard label="Resolved" value={42} hint="92% rate" />);
    expect(screen.getByText("Resolved")).toBeInTheDocument();
    expect(screen.getByText("42")).toBeInTheDocument();
    expect(screen.getByText("92% rate")).toBeInTheDocument();
  });
});
