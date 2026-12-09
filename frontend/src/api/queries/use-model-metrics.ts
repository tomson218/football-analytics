import { useQuery } from '@tanstack/react-query';
import { api } from '@/api';
import { zModelMetricsResponse } from '@/api/generated/zod.gen';

async function fetchModelMetrics() {
    const { data: responseBody } = await api.get('/predict/model-metrics');
    return zModelMetricsResponse.parse(responseBody);
}

export function useModelMetrics() {
    return useQuery({ queryKey: ['model-metrics'], queryFn: fetchModelMetrics });
}
