import { vi } from 'vitest';
import { api } from '@/api';

export const dataStats = {
    total_matches: 8621,
    total_leagues: 5,
    season_start: '2020/21',
    season_end: '2024/25',
};

export const modelMetrics = {
    model_name: '6-Feature (6 features)',
    features_count: 6,
    test_auc: 0.72,
    test_accuracy: 0.71,
    test_f1: 0.8,
};

export const featureImportance = {
    odd_home: 25.5,
    odd_away: 9.4,
    max_home: 11.7,
    max_draw: 18,
    max_away: 27.6,
    handi_size: 0,
};

export const prediction = { probability: 0.7412, implied_probability: 0.7986, is_value_bet: false };

const responses: Record<string, unknown> = {
    '/predict/data-stats': dataStats,
    '/predict/model-metrics': modelMetrics,
    '/predict/feature-importance': featureImportance,
};

export function mockGet() {
    return vi.spyOn(api, 'get').mockImplementation(async (url) => ({ data: responses[url] }));
}

export function mockPost() {
    return vi.spyOn(api, 'post').mockResolvedValue({ data: prediction });
}
