import { useMutation } from '@tanstack/react-query';
import { api } from '@/api';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { zOddsPredictionResponse } from '@/api/generated/zod.gen';

async function predictHomeNoLose(odds: OddsPredictionRequest) {
    const { data: responseBody } = await api.post('/predict/home-no-lose', odds);
    return zOddsPredictionResponse.parse(responseBody);
}

export function usePredictHomeNoLose() {
    return useMutation({ mutationFn: predictHomeNoLose });
}
