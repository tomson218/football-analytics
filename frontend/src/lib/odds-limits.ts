import { zOddsPredictionRequest } from '@/api/generated/zod.gen';
import type { FieldName } from '@/types/field-name';

// Allowed input range of a field, defined by the backend
export function getOddsLimits(name: FieldName) {
  const { minValue, maxValue } = zOddsPredictionRequest.shape[name];
  return { min: minValue ?? undefined, max: maxValue ?? undefined };
}
