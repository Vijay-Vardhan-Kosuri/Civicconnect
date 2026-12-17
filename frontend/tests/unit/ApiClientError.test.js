import { describe, it, expect } from "vitest";
import { extractApiError } from "../../src/api/client";

describe("extractApiError", () => {
  it("extracts detail or field error messages", () => {
    expect(extractApiError({ response: { data: { detail: "Forbidden" } } })).toBe("Forbidden");
    expect(
      extractApiError({
        response: { data: { message: "Validation", errors: { email: ["Already exists."] } } },
      })
    ).toBe("email: Already exists.");
    expect(extractApiError({}, "Fallback")).toBe("Fallback");
  });
});
