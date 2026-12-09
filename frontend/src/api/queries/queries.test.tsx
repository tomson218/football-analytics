import { renderHook, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { api } from '@/api';
import { dataStats, featureImportance, mockGet, modelMetrics } from '@/test/mock-api';
import { QueryProvider } from '@/test/QueryProvider';
import { useDataStats } from './use-data-stats';
import { useFeatureImportance } from './use-feature-importance';
import { useModelMetrics } from './use-model-metrics';

interface QueryCase {
    url: string;
    useTestedQuery: () => { data?: unknown; isError: boolean };
    expected: unknown;
}

const queryCases: QueryCase[] = [
    { url: '/predict/data-stats', useTestedQuery: useDataStats, expected: dataStats },
    {
        url: '/predict/feature-importance',
        useTestedQuery: useFeatureImportance,
        expected: featureImportance,
    },
    { url: '/predict/model-metrics', useTestedQuery: useModelMetrics, expected: modelMetrics },
];

describe.each(queryCases)('query of $url', ({ url, useTestedQuery, expected }) => {
    it('returns the response', async () => {
        mockGet();
        const { result } = renderHook(() => useTestedQuery(), { wrapper: QueryProvider });

        await waitFor(() => expect(result.current.data).toEqual(expected));
    });

    it('calls the right endpoint', async () => {
        const getRequest = mockGet();
        renderHook(() => useTestedQuery(), { wrapper: QueryProvider });

        await waitFor(() => {
            const result = getRequest.mock.calls;

            expect(result).toEqual([[url]]);
        });
    });

    it('rejects a response that does not match the schema', async () => {
        vi.spyOn(api, 'get').mockResolvedValue({ data: { unexpected: true } });
        const { result } = renderHook(() => useTestedQuery(), { wrapper: QueryProvider });

        await waitFor(() => expect(result.current.isError).toBe(true));
    });
});
