import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { AuditLogsPage } from "../../src/pages/AuditLogsPage";

vi.mock("../../src/services/auditService", () => ({
  auditService: {
    list: vi.fn().mockResolvedValue({
      count: 1,
      total_pages: 1,
      results: [
        {
          id: 1,
          created_at: "2026-12-16T10:00:00Z",
          user_email: "super@civic.gov",
          action: "LOGIN_SUCCESS",
          entity_type: "User",
          entity_id: "1",
          description: "Logged in",
          ip_address: "127.0.0.1",
        },
      ],
    }),
  },
}));

describe("AuditLogsPage", () => {
  it("renders audit log entries", async () => {
    render(
      <MemoryRouter>
        <AuditLogsPage />
      </MemoryRouter>
    );
    expect(await screen.findByText("LOGIN_SUCCESS")).toBeInTheDocument();
    expect(screen.getByText("super@civic.gov")).toBeInTheDocument();
  });
});
