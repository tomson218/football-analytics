import { useFormContext } from 'react-hook-form';
import { Input } from '@/components/ui/Input';
import { getOddsLimits } from '@/lib/odds-limits';
import { fieldConfig } from '@/components/prediction/field-config';
import type { FieldProps } from '@/types/field-props';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';

export function FieldInput({ fieldName }: FieldProps) {
    const { register } = useFormContext<OddsPredictionRequest>();
    const { step, placeholder } = fieldConfig[fieldName];
    const { min, max } = getOddsLimits(fieldName);

    return (
        <Input
            id={fieldName}
            type="number"
            min={min}
            max={max}
            step={step}
            placeholder={placeholder}
            className="h-10"
            {...register(fieldName, { valueAsNumber: true })}
        />
    );
}
