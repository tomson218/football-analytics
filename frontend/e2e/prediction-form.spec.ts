import { expect, test, type Page } from '@playwright/test';
import type { OddsPredictionRequest, OddsPredictionResponse } from '../src/api/generated/types.gen.ts';

const API_URL = 'http://localhost:8080';

const odds: OddsPredictionRequest = {
    odd_home: 1.85,
    odd_away: 4.2,
    max_home: 1.92,
    max_draw: 3.6,
    max_away: 4.4,
    handi_size: -0.5,
};

const labels: Record<keyof OddsPredictionRequest, string> = {
    odd_home: 'Odd Home',
    odd_away: 'Odd Away',
    max_home: 'Max Home',
    max_draw: 'Max Draw',
    max_away: 'Max Away',
    handi_size: 'Handi Size',
};

async function fillOdds(page: Page, values: OddsPredictionRequest) {
    for (const [fieldName, label] of Object.entries(labels)) {
        await page.getByLabel(label).fill(String(values[fieldName as keyof OddsPredictionRequest]));
    }
}

const predict = (page: Page) => page.getByRole('button', { name: 'Predict' }).click();

const readSmallCard = (page: Page, title: string) =>
    page
        .getByRole('region', { name: 'Prediction result' })
        .getByRole('article')
        .filter({ has: page.getByRole('heading', { name: title, exact: true }) })
        .getByRole('paragraph')
        .textContent();

const toPercent = (fraction: number) => `${(fraction * 100).toFixed(1)}%`;

test.describe('prediction form', () => {
    test.beforeEach(async ({ page }) => {
        await page.goto('/');
    });

    test.describe('when valid odds are submitted', () => {
        test('shows the prediction of the API', async ({ page, request }) => {
            const response = await request.post(`${API_URL}/predict/home-no-lose`, { data: odds });
            const prediction: OddsPredictionResponse = await response.json();
            await fillOdds(page, odds);
            await predict(page);

            const result = {
                probability: await page.getByRole('img', { name: /^Probability/ }).getAttribute('aria-label'),
                impliedProbability: await readSmallCard(page, 'Implied Probability'),
                valueBet: await readSmallCard(page, 'Value Bet'),
            };
            const expected = {
                probability: `Probability: ${toPercent(prediction.probability)}`,
                impliedProbability: toPercent(prediction.implied_probability),
                valueBet: prediction.is_value_bet ? '✓ Yes' : '✗ No',
            };

            expect(result).toEqual(expected);
        });

        test('starts a new prediction with the default values', async ({ page }) => {
            await fillOdds(page, odds);
            await predict(page);
            const newPredictionButton = page.getByRole('button', { name: 'New Prediction' });
            await newPredictionButton.click();
            await newPredictionButton.waitFor({ state: 'detached' });

            const result = {
                resultCount: await page.getByRole('region', { name: 'Prediction result' }).count(),
                oddHome: await page.getByLabel('Odd Home').inputValue(),
            };
            const expected = { resultCount: 0, oddHome: '1.04' };

            expect(result).toEqual(expected);
        });
    });

    test.describe('when a value is out of range', () => {
        test('shows the limit and sends no prediction', async ({ page }) => {
            const predictionRequests: string[] = [];
            page.on('request', (sentRequest) => {
                if (sentRequest.url().endsWith('/predict/home-no-lose')) predictionRequests.push(sentRequest.url());
            });
            await fillOdds(page, { ...odds, odd_home: 30 });
            await predict(page);

            const result = {
                message: await page.getByText('Odd Home cannot exceed').textContent(),
                requestCount: predictionRequests.length,
            };
            const expected = { message: 'Odd Home cannot exceed 26.13', requestCount: 0 };

            expect(result).toEqual(expected);
        });
    });
});
