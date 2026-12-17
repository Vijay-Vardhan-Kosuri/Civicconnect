import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { DepartmentsPage } from "../../src/pages/DepartmentsPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/departmentService", () => ({
  departmentService: {
    list: vi.fn().mockResolvedValue([
      { id: 1, code: "ROADS", name: "Roads & Infrastructure", municipality_name: "North Metro", open_complaints: 3, total_complaints: 10, is_active: true },
    ]),
  },
}));
vi.mock("../../src/services/locationService", () => ({
  locationService: { municipalities: vi.fn().mockResolvedValue([]) },
}));

describe("DepartmentsPage", () => {
  it("renders departments table and Add Department button", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <DepartmentsPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("Roads & Infrastructure")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Add Department/i })).toBeInTheDocument();
  });
});
