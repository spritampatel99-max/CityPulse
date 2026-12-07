import { expect, test } from "@playwright/test";

test("landing page renders and links to the dashboard", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: /one honest view/i })).toBeVisible();
  await expect(page.getByRole("link", { name: /open dashboard/i })).toHaveAttribute("href", "/dashboard");
});

test("login form validates empty input", async ({ page }) => {
  await page.goto("/login");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByText("Username is required")).toBeVisible();
});
