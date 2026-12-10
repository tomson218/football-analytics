import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { Header } from './Header';

describe('Header', () => {
    it('has one main heading', () => {
        render(<Header />);

        const result = screen.getAllByRole('heading', { level: 1 }).map(({ textContent }) => textContent);
        const expected = ['Football Analytics'];

        expect(result).toEqual(expected);
    });

    it('has a named navigation', () => {
        render(<Header />);

        const result = screen.getByRole('navigation').getAttribute('aria-label');
        const expected = 'Main navigation';

        expect(result).toBe(expected);
    });
});
