import { test, expect } from '@playwright/test';

test.describe('Core User Flows', () => {
  test('should load the landing page', async ({ page }) => {
    await page.goto('/');
    // Check if the page has loaded successfully by verifying the title
    await expect(page).toHaveTitle(/LAIS|Land Acquisition Intelligence System/i); 
  });

  test('should navigate to login page', async ({ page }) => {
    await page.goto('/login');
    // Just verifying that the form renders
    await expect(page.locator('form').first()).toBeVisible({ timeout: 10000 });
  });
});
