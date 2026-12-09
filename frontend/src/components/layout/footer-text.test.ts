import { describe, expect, it } from 'vitest';
import { dataStats, modelMetrics } from '@/test/mock-api';
import { formatDatasetSize, formatModelAuc, formatSeasonRange } from './footer-text';

describe('formatDatasetSize', () => {
    it.each([
        [dataStats, `${(8621).toLocaleString()} matches • 5 leagues`],
        [undefined, '—'],
    ])('for %j returns %s', (stats, expected) => {
        const result = formatDatasetSize(stats);

        expect(result).toBe(expected);
    });
});

describe('formatSeasonRange', () => {
    it.each([
        [dataStats, 'Seasons 2020/21 – 2024/25'],
        [undefined, '—'],
    ])('for %j returns %s', (stats, expected) => {
        const result = formatSeasonRange(stats);

        expect(result).toBe(expected);
    });
});

describe('formatModelAuc', () => {
    it.each([
        [modelMetrics, 0.72],
        [undefined, '—'],
    ])('for %j returns %s', (metrics, expected) => {
        const result = formatModelAuc(metrics);

        expect(result).toBe(expected);
    });
});
