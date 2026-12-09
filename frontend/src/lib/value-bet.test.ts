import { describe, expect, it } from 'vitest';
import { getValueBetColor, getValueBetLabel } from './value-bet';

describe('getValueBetLabel', () => {
    it.each([
        [true, '✓ Yes'],
        [false, '✗ No'],
    ])('for %s returns %s', (isValueBet, expected) => {
        const result = getValueBetLabel(isValueBet);

        expect(result).toBe(expected);
    });
});

describe('getValueBetColor', () => {
    it.each([
        [true, 'text-emerald-600'],
        [false, 'text-red-500'],
    ])('for %s returns %s', (isValueBet, expected) => {
        const result = getValueBetColor(isValueBet);

        expect(result).toBe(expected);
    });
});
