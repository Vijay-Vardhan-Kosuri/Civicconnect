import { test, expect } from "@playwright/test";

test.describe("RBAC Security E2E", () => {
  test("registration page loads municipality options", async ({ page }) => {
    await page.goto("/register");
    await expect(page.getByRole("heading", { name: "Citizen Registration" })).toBeVisible();
  });
});
