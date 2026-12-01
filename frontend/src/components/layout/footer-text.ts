import type { DataStatsResponse, ModelMetricsResponse } from '@/api/generated/types.gen';

const PLACEHOLDER = '—';

export function formatDatasetSize(stats?: DataStatsResponse) {
  return stats
    ? `${stats.total_matches.toLocaleString()} matches • ${stats.total_leagues} leagues`
    : PLACEHOLDER;
}

export function formatSeasonRange(stats?: DataStatsResponse) {
  return stats ? `Seasons ${stats.season_start} – ${stats.season_end}` : PLACEHOLDER;
}

export function formatModelAuc(metrics?: ModelMetricsResponse) {
  return metrics?.test_auc ?? PLACEHOLDER;
}
