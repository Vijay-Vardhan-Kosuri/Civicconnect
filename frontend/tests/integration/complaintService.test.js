import { describe, it, expect, vi } from "vitest";
import { complaintService } from "../../src/services/complaintService";
import apiClient from "../../src/api/client";

vi.mock("../../src/api/client", () => ({
  default: {
    get: vi.fn().mockResolvedValue({ data: { results: [] } }),
    post: vi.fn().mockResolvedValue({ data: { id: 1 } }),
    patch: vi.fn().mockResolvedValue({ data: { id: 1 } }),
  },
}));

describe("complaintService", () => {
  it("calls expected REST endpoints", async () => {
    await complaintService.list({ status: "SUBMITTED" });
    expect(apiClient.get).toHaveBeenCalledWith("/complaints/", { params: { status: "SUBMITTED" } });
    await complaintService.verify(5, { notes: "OK" });
    expect(apiClient.post).toHaveBeenCalledWith("/complaints/5/verify/", { notes: "OK" });
  });
});
