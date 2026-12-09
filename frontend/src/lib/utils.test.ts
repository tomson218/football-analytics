import { describe, expect, it } from 'vitest';
import { cn, formatPercent } from './utils';

describe('cn', () => {
    it('lets the last conflicting Tailwind class win', () => {
        const result = cn('p-2 text-sm', 'p-4');
        const expected = 'text-sm p-4';

        expect(result).toBe(expected);
    });

    it('skips classes that are turned off', () => {
        const result = cn('block', false, undefined);
        const expected = 'block';

        expect(result).toBe(expected);
    });
});

describe('formatPercent', () => {
    it.each([
        [0, '0.0'],
        [0.7412, '74.1'],
        [1, '100.0'],
    ])('formats %d as %s', (fraction, expected) => {
        const result = formatPercent(fraction);

        expect(result).toBe(expected);
    });
});
