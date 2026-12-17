import { describe, it, expect } from "vitest";
import { COMPLAINT_STATUSES, formatStatusLabel, PRIORITIES } from "../../src/constants/statuses";

describe("Status constants", () => {
  it("defines all 14 complaint statuses and 4 priorities", () => {
    expect(COMPLAINT_STATUSES).toHaveLength(14);
    expect(PRIORITIES).toEqual(["LOW", "MEDIUM", "HIGH", "CRITICAL"]);
    expect(formatStatusLabel("RESOLUTION_SUBMITTED")).toBe("Resolution Submitted");
  });
});
