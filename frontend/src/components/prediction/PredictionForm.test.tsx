import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it } from 'vitest';
import { mockGet, mockPost, prediction } from '@/test/mock-api';
import { QueryProvider } from '@/test/QueryProvider';
import { PredictionForm } from './PredictionForm';

const getInput = (label: RegExp) => screen.getByLabelText<HTMLInputElement>(label);

async function replaceValue(label: RegExp, newValue: string) {
    await userEvent.clear(getInput(label));
    await userEvent.type(getInput(label), newValue);
}

const submit = () => userEvent.click(screen.getByRole('button', { name: 'Predict' }));

const getVisibleParts = () => ({
    prediction: screen.queryByText('74.1%') !== null,
    error: screen.queryByRole('alert') !== null,
    resetButton: screen.queryByRole('button', { name: 'New prediction' }) !== null,
});

describe('PredictionForm', () => {
    beforeEach(() => {
        mockGet();
        render(<PredictionForm />, { wrapper: QueryProvider });
    });

    describe('at the start', () => {
        it('starts without a prediction, an error or a reset button', () => {
            const result = getVisibleParts();
            const expected = { prediction: false, error: false, resetButton: false };

            expect(result).toEqual(expected);
        });
    });

    describe('when valid odds are submitted', () => {
        it('sends the odds as numbers', async () => {
            const postRequest = mockPost();
            await replaceValue(/Average home odds/, '1.85');
            await replaceValue(/Asian handicap/, '-0.5');
            await submit();

            const result = postRequest.mock.calls;
            const odds = {
                odd_home: 1.85,
                odd_away: 1.08,
                max_home: 1.06,
                max_draw: 2.2,
                max_away: 1.1,
                handi_size: -0.5,
            };
            const expected = [['/predict/home-no-lose', odds]];

            expect(result).toEqual(expected);
        });

        it('blocks the button while the prediction is loading', async () => {
            mockPost().mockReturnValue(new Promise(() => {}));
            await submit();

            const pendingButton = await screen.findByRole('button', { name: 'Predicting...' });
            const result = pendingButton.hasAttribute('disabled');
            const expected = true;

            expect(result).toBe(expected);
        });

        it('shows the prediction', async () => {
            mockPost();
            await submit();
            await screen.findByText('74.1%');

            const result = getVisibleParts();
            const expected = { prediction: true, error: false, resetButton: true };

            expect(result).toEqual(expected);
        });

        it('starts again after "New prediction"', async () => {
            mockPost();
            await replaceValue(/Average home odds/, '1.85');
            await submit();
            await userEvent.click(await screen.findByRole('button', { name: 'New prediction' }));

            const result = { ...getVisibleParts(), oddHome: getInput(/Average home odds/).value };
            const expected = { prediction: false, error: false, resetButton: false, oddHome: '1.04' };

            expect(result).toEqual(expected);
        });
    });

    describe('when the odds are not valid', () => {
        // The browser blocks these values itself, because the inputs have min and max
        it.each([
            ['below the minimum', '1', { rangeUnderflow: true, rangeOverflow: false, requestCount: 0 }],
            ['above the maximum', '30', { rangeUnderflow: false, rangeOverflow: true, requestCount: 0 }],
        ])('does not send odds %s', async (description, odds, expected) => {
            const postRequest = mockPost();
            await replaceValue(/Average home odds/, odds);
            await submit();
            const { rangeUnderflow, rangeOverflow } = getInput(/Average home odds/).validity;

            const result = { rangeUnderflow, rangeOverflow, requestCount: postRequest.mock.calls.length };

            expect(result, description).toEqual(expected);
        });

        it('does not send an empty field', async () => {
            const postRequest = mockPost();
            await userEvent.clear(getInput(/Highest draw odds/));
            await submit();

            const result = [(await screen.findByText('Enter a number')).textContent, postRequest.mock.calls.length];
            const expected = ['Enter a number', 0];

            expect(result).toEqual(expected);
        });

        it('removes the message when the value is corrected', async () => {
            mockPost();
            await userEvent.clear(getInput(/Highest draw odds/));
            await submit();
            await screen.findByText('Enter a number');
            await userEvent.type(getInput(/Highest draw odds/), '3.5');

            const result = screen.queryByText('Enter a number');
            const expected = null;

            expect(result).toBe(expected);
        });
    });

    describe('when the API fails', () => {
        it('announces an error of the API', async () => {
            mockPost().mockRejectedValue(new Error('Network Error'));
            await submit();

            const result = (await screen.findByRole('alert')).textContent;
            const expected =
                'No answer from the modelNetwork Error. Check that the API is running, then press Predict again.';

            expect(result).toBe(expected);
        });

        it('reports a response that does not match the schema', async () => {
            mockPost().mockResolvedValue({ data: { probability: 'high' } });
            await submit();
            await screen.findByRole('alert');

            const result = getVisibleParts();
            const expected = { prediction: false, error: true, resetButton: false };

            expect(result).toEqual(expected);
        });

        it('recovers after an error', async () => {
            const postRequest = mockPost().mockRejectedValueOnce(new Error('Network Error'));
            await submit();
            await screen.findByRole('alert');
            postRequest.mockResolvedValue({ data: prediction });
            await submit();
            await screen.findByText('74.1%');

            const result = getVisibleParts();
            const expected = { prediction: true, error: false, resetButton: true };

            expect(result).toEqual(expected);
        });
    });
});
