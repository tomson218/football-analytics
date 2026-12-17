import { expect, test } from '@playwright/test';

// The layout on a small phone: the CSS of index.css, which unit tests in jsdom do not apply.
test.describe('small screen', () => {
    test.use({ viewport: { width: 320, height: 640 } });

    test.beforeEach(async ({ page }) => {
        await page.goto('/');
    });

    test('fits the width without horizontal scrolling', async ({ page }) => {
        const result = await page.evaluate('document.documentElement.scrollWidth');
        const expected = 320;

        expect(result).toBe(expected);
    });

    test('names the GitHub link although its text is hidden', async ({ page }) => {
        const result = await page.getByRole('link', { name: 'GitHub' }).count();
        const expected = 1;

        expect(result).toBe(expected);
    });

    test.describe('on a touch phone', () => {
        // mobile Chrome scrolls a focused field to the top edge, desktop Chrome to the middle
        test.use({ viewport: { width: 375, height: 800 }, isMobile: true, hasTouch: true });

        test('keeps the label of the first invalid field below the sticky header', async ({ page }) => {
            await page.getByLabel('Max Draw').fill('');
            await page.evaluate('window.scrollTo(0, document.body.scrollHeight)');
            await page.getByRole('button', { name: 'Predict' }).click();
            await expect(page.getByLabel('Max Draw')).toBeFocused();

            const headerBox = await page.getByRole('banner').boundingBox();
            const labelBox = await page.locator('label', { hasText: 'Max Draw' }).boundingBox();
            const result = labelBox!.y >= headerBox!.y + headerBox!.height;
            const expected = true;

            expect(result).toBe(expected);
        });
    });
});
