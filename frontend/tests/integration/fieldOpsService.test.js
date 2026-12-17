import { describe, it, expect, vi } from "vitest";
import { fieldOpsService } from "../../src/services/fieldOpsService";
import apiClient from "../../src/api/client";

vi.mock("../../src/api/client", () => ({
  default: {
    get: vi.fn().mockResolvedValue({ data: [] }),
    post: vi.fn().mockResolvedValue({ data: { id: 1 } }),
  },
}));

describe("fieldOpsService", () => {
  it("calls field operations tasks, progress, and resolution approval endpoints", async () => {
    await fieldOpsService.tasks({ status: "pending" });
    expect(apiClient.get).toHaveBeenCalledWith("/field-operations/tasks/", { params: { status: "pending" } });
    await fieldOpsService.approveResolution(3, "Approved");
    expect(apiClient.post).toHaveBeenCalledWith("/field-operations/resolutions/3/approve/", { comments: "Approved" });
  });
});
