import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { RegisterPage } from "../../src/pages/RegisterPage";
import { ToastProvider } from "../../src/contexts/ToastContext";

vi.mock("../../src/contexts/AuthContext", () => ({
  useAuth: () => ({ register: vi.fn() }),
}));
vi.mock("../../src/services/locationService", () => ({
  locationService: {
    municipalities: vi.fn().mockResolvedValue([{ id: 1, name: "North Metro" }]),
    wards: vi.fn().mockResolvedValue([]),
  },
}));

describe("RegisterPage", () => {
  it("renders citizen registration fields and municipality selector", async () => {
    render(
      <ToastProvider>
        <MemoryRouter>
          <RegisterPage />
        </MemoryRouter>
      </ToastProvider>
    );
    expect(screen.getByText("Citizen Registration")).toBeInTheDocument();
    expect(await screen.findByText("North Metro")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Create Citizen Account/i })).toBeInTheDocument();
  });
});
