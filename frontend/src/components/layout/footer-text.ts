import type { DataStatsResponse, ModelMetricsResponse } from '@/api/generated/types.gen';

const PLACEHOLDER = '—';

export function formatDatasetSize(dataStats?: DataStatsResponse) {
    return dataStats
        ? `${dataStats.total_matches.toLocaleString()} matches • ${dataStats.total_leagues} leagues`
        : PLACEHOLDER;
}

export function formatSeasonRange(dataStats?: DataStatsResponse) {
    return dataStats ? `Seasons ${dataStats.season_start} – ${dataStats.season_end}` : PLACEHOLDER;
}

export function formatModelAuc(modelMetrics?: ModelMetricsResponse) {
    return modelMetrics?.test_auc ?? PLACEHOLDER;
}
