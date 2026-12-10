import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { prediction } from '@/test/mock-api';
import { ResultDisplay } from './ResultDisplay';

describe('ResultDisplay', () => {
    describe('probabilities', () => {
        it('shows both probabilities as percentages', () => {
            render(<ResultDisplay prediction={prediction} />);

            const result = screen.getAllByText(/%$/).map(({ textContent }) => textContent);
            const expected = ['74.1%', '54.0%'];

            expect(result).toEqual(expected);
        });
    });

    describe('probability bar', () => {
        it('describes the probability bar for screen readers', () => {
            render(<ResultDisplay prediction={prediction} />);

            const result = screen.getByRole('img').getAttribute('aria-label');
            const expected = 'Probability: 74.1%';

            expect(result).toBe(expected);
        });

        it('fills the bar to the probability', () => {
            render(<ResultDisplay prediction={{ ...prediction, probability: 0.25 }} />);
            const bar = screen.getByRole('img').firstElementChild as HTMLElement;

            const result = bar.style.width;
            const expected = '25%';

            expect(result).toBe(expected);
        });
    });

    describe('value bet', () => {
        it.each([
            [true, '✓ Yes'],
            [false, '✗ No'],
        ])('shows a value bet of %s', (isValueBet, expected) => {
            render(<ResultDisplay prediction={{ ...prediction, is_value_bet: isValueBet }} />);

            const result = screen.getByText('Value Bet').closest('article')?.querySelector('p')?.textContent;

            expect(result).toBe(expected);
        });
    });
});
