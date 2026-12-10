import { describe, expect, it } from 'vitest';
import { getOddsLimits } from './odds-limits';

describe('getOddsLimits', () => {
    it.each([
        ['odd_home', { min: 1.04, max: 26.13 }],
        ['odd_away', { min: 1.08, max: 41.22 }],
        ['max_home', { min: 1.06, max: 35 }],
        ['max_draw', { min: 2.2, max: 24 }],
        ['max_away', { min: 1.1, max: 65 }],
        ['handi_size', { min: -3.5, max: 2.8 }],
    ] as const)('reads the limits of %s from the generated schema', (fieldName, expected) => {
        const result = getOddsLimits(fieldName);

        expect(result).toEqual(expected);
    });
});
