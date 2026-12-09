import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { zOddsPredictionRequest } from '@/api/generated/zod.gen';
import { getOddsError } from '@/lib/odds-error';
import { getOddsLimits } from '@/lib/odds-limits';

const defaultValues = {
    odd_home: getOddsLimits('odd_home').min,
    odd_away: getOddsLimits('odd_away').min,
    max_home: getOddsLimits('max_home').min,
    max_draw: getOddsLimits('max_draw').min,
    max_away: getOddsLimits('max_away').min,
    handi_size: getOddsLimits('handi_size').min,
};

export function useOddsForm() {
    return useForm<OddsPredictionRequest>({
        resolver: zodResolver(zOddsPredictionRequest, { error: getOddsError }),
        defaultValues,
    });
}
