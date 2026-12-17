import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { Spinner } from './Spinner';

describe('Spinner', () => {
    describe('on its own', () => {
        it('tells screen readers that something is loading', () => {
            render(<Spinner />);

            const result = screen.queryByRole('status', { name: 'Loading' }) !== null;
            const expected = true;

            expect(result).toBe(expected);
        });
    });

    describe('when aria-hidden', () => {
        it('is not announced', () => {
            render(<Spinner aria-hidden />);

            const result = screen.queryByRole('status');
            const expected = null;

            expect(result).toBe(expected);
        });
    });
});
