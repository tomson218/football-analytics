import { useFormContext } from 'react-hook-form';
import type { FieldProps } from '@/types/field-props';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';

export function FieldError({ fieldName }: FieldProps) {
    const { formState } = useFormContext<OddsPredictionRequest>();
    const errorMessage = formState.errors[fieldName]?.message;

    return errorMessage ? <p className="text-xs text-red-500">{errorMessage}</p> : null;
}
