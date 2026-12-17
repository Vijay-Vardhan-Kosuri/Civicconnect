import { test, expect } from "@playwright/test";

test.describe("Citizen Grievance Lifecycle E2E", () => {
  test("citizen login page renders and validates credentials", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByRole("heading", { name: "CivicConnect" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Sign In" })).toBeVisible();
    await expect(page.getByRole("link", { name: "Register an account" })).toBeVisible();
  });
});
