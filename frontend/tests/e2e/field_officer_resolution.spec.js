import { test, expect } from "@playwright/test";

test.describe("Field Officer Resolution E2E", () => {
  test("unauthenticated access to field operations redirects to login", async ({ page }) => {
    await page.goto("/field-operations");
    await expect(page).toHaveURL(/\/login/);
  });
});
