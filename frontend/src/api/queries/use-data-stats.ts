import { useQuery } from '@tanstack/react-query';
import { api } from '@/api';
import { zDataStatsResponse } from '@/api/generated/zod.gen';

async function fetchDataStats() {
  const { data } = await api.get('/predict/data-stats');
  return zDataStatsResponse.parse(data);
}

export function useDataStats() {
  return useQuery({ queryKey: ['data-stats'], queryFn: fetchDataStats });
}
