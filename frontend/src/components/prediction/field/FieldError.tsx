import { useFormContext } from 'react-hook-form';
import type { FieldProps } from '@/types/field-props';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';

export function FieldError({ name }: FieldProps) {
  const { formState } = useFormContext<OddsPredictionRequest>();
  const message = formState.errors[name]?.message;

  return message ? <p className="text-xs text-red-500">{message}</p> : null;
}
