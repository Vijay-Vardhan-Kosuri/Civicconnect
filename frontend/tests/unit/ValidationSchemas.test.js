import { describe, it, expect } from "vitest";
import { loginSchema, registerSchema, complaintSchema, feedbackSchema } from "../../src/validations/schemas";

describe("Zod validation schemas", () => {
  it("validates login schema", () => {
    expect(loginSchema.safeParse({ email: "a@b.com", password: "secret" }).success).toBe(true);
    expect(loginSchema.safeParse({ email: "bad", password: "" }).success).toBe(false);
  });

  it("rejects mismatched passwords in registerSchema", () => {
    const res = registerSchema.safeParse({
      full_name: "Citizen",
      email: "c@example.com",
      phone_number: "9876543210",
      password: "Password123",
      confirm_password: "DifferentPassword",
      address: "123 Street",
      municipality: "1",
      ward: "1",
    });
    expect(res.success).toBe(false);
  });

  it("validates complaintSchema and feedbackSchema", () => {
    expect(
      complaintSchema.safeParse({
        title: "Broken streetlamp",
        description: "Streetlamp at corner has been out for 3 days.",
        category: "1",
        municipality: "1",
        ward: "1",
        exact_location: "Corner of 5th",
        address: "5th Street",
      }).success
    ).toBe(true);

    expect(
      feedbackSchema.safeParse({
        resolution_rating: 5,
        satisfaction_rating: 5,
        officer_professionalism_rating: 5,
        resolution_quality: "EXCELLENT",
      }).success
    ).toBe(true);
  });
});
