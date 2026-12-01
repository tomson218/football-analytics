import { useQuery } from '@tanstack/react-query';
import { api } from '@/api';
import { zFeatureImportanceResponse } from '@/api/generated/zod.gen';

async function fetchFeatureImportance() {
  const { data } = await api.get('/predict/feature-importance');
  return zFeatureImportanceResponse.parse(data);
}

export function useFeatureImportance() {
  return useQuery({ queryKey: ['feature-importance'], queryFn: fetchFeatureImportance });
}
