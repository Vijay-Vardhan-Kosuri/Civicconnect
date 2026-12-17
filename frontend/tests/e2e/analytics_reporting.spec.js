import { test, expect } from "@playwright/test";

test.describe("Analytics & Reporting E2E", () => {
  test("unauthenticated access to analytics redirects to login", async ({ page }) => {
    await page.goto("/analytics");
    await expect(page).toHaveURL(/\/login/);
  });
});
