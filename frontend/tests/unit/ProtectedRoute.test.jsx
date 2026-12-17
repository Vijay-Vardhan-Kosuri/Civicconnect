import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { ProtectedRoute } from "../../src/routes/ProtectedRoute";

const mockAuth = { user: null, loading: false, isAuthenticated: false };
vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => mockAuth,
}));

describe("ProtectedRoute", () => {
  it("blocks unauthorized roles with Access Restricted message", () => {
    mockAuth.user = { id: 1, role_code: "CITIZEN", role_name: "Citizen" };
    mockAuth.isAuthenticated = true;

    render(
      <MemoryRouter>
        <ProtectedRoute allowedRoles={["SUPER_ADMIN"]}>
          <div>Secret Admin Panel</div>
        </ProtectedRoute>
      </MemoryRouter>
    );
    expect(screen.getByText("Access Restricted")).toBeInTheDocument();
    expect(screen.queryByText("Secret Admin Panel")).not.toBeInTheDocument();
  });
});
