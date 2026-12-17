import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { UsersManagementPage } from "../../src/pages/UsersManagementPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/services/userService", () => ({
  userService: {
    list: vi.fn().mockResolvedValue([
      { id: 1, full_name: "Suresh Patil", email: "roads.admin@civic.gov", role_code: "DEPARTMENT_ADMIN", department_name: "Roads", is_active: true },
    ]),
    roles: vi.fn().mockResolvedValue([]),
  },
}));
vi.mock("../../src/services/locationService", () => ({
  locationService: { municipalities: vi.fn().mockResolvedValue([]) },
}));
vi.mock("../../src/services/departmentService", () => ({
  departmentService: { list: vi.fn().mockResolvedValue([]) },
}));

describe("UsersManagementPage", () => {
  it("renders users list and Create User button", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <UsersManagementPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(await screen.findByText("Suresh Patil")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Create User/i })).toBeInTheDocument();
  });
});
