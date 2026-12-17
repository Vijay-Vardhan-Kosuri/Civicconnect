import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { ProfilePage } from "../../src/pages/ProfilePage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({
    user: { full_name: "Citizen One", email: "citizen@example.com", role_code: "CITIZEN" },
    refreshUser: vi.fn(),
  }),
}));

describe("ProfilePage", () => {
  it("renders account info and change password form", () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <ProfilePage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(screen.getByText("Account Information")).toBeInTheDocument();
    expect(screen.getByText("Change Password")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Save Profile/i })).toBeInTheDocument();
  });
});
