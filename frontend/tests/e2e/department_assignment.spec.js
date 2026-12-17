import { test, expect } from "@playwright/test";

test.describe("Department Assignment Flow E2E", () => {
  test("unauthenticated access to complaints redirects to login", async ({ page }) => {
    await page.goto("/complaints");
    await expect(page).toHaveURL(/\/login/);
  });
});
