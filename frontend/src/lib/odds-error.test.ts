import { describe, expect, it } from 'vitest';
import { zOddsPredictionRequest } from '@/api/generated/zod.gen';
import { getOddsError } from './odds-error';

const validOdds = {
    odd_home: 1.85,
    odd_away: 4.2,
    max_home: 1.92,
    max_draw: 3.6,
    max_away: 4.4,
    handi_size: -0.5,
};

function getMessages(changes: Record<string, unknown>) {
    const validation = zOddsPredictionRequest.safeParse({ ...validOdds, ...changes }, { error: getOddsError });
    return validation.error?.issues.map((issue) => issue.message) ?? [];
}

describe('getOddsError', () => {
    it.each([
        [{}, []],
        [{ odd_home: 1 }, ['At least 1.04']],
        [{ max_away: 66 }, ['At most 65']],
        [{ handi_size: Number.NaN }, ['Enter a number']],
        [{ max_draw: 'cheap' }, ['Enter a number']],
        [{ odd_home: 1, odd_away: 1 }, ['At least 1.04', 'At least 1.08']],
    ])('for %j returns %j', (changes, expected) => {
        const result = getMessages(changes);

        expect(result).toEqual(expected);
    });
});
