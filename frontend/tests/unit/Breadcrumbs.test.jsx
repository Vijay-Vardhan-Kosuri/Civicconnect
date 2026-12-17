import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Breadcrumbs } from "../../src/components/ui/Breadcrumbs";

describe("Breadcrumbs", () => {
  it("renders home link and breadcrumb items", () => {
    render(
      <MemoryRouter>
        <Breadcrumbs items={[{ label: "Complaints", to: "/complaints" }, { label: "CC-2026-000001" }]} />
      </MemoryRouter>
    );
    expect(screen.getByText("Home")).toBeInTheDocument();
    expect(screen.getByText("Complaints")).toBeInTheDocument();
    expect(screen.getByText("CC-2026-000001")).toBeInTheDocument();
  });
});
