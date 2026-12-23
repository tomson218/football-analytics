import { useFormContext } from 'react-hook-form';
import { useFeatureImportance } from '@/api/queries/use-feature-importance';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { Input } from '@/components/ui/Input';
import { Label } from '@/components/ui/Label';
import { fieldConfig } from '@/components/prediction/field-config';
import { getOddsLimits } from '@/lib/odds-limits';
import type { FieldName } from '@/types/field-name';

export function OddsField({ fieldName }: { fieldName: FieldName }) {
    const { register, formState } = useFormContext<OddsPredictionRequest>();
    const { data: importance } = useFeatureImportance();

    const { label, fullLabel, step, placeholder } = fieldConfig[fieldName];
    const { min, max } = getOddsLimits(fieldName);

    // the importance comes from the API, so it can be missing
    const importancePercent = importance?.[fieldName];
    const hasImportance = importancePercent !== undefined;
    const errorMessage = formState.errors[fieldName]?.message;
    const hasError = errorMessage !== undefined;
    const errorId = `${fieldName}-error`;

    return (
        <>
            <Label htmlFor={fieldName} className="field-label">
                {label}
                {hasImportance && <span className="field-importance">{importancePercent}%</span>}
            </Label>
            <Input
                id={fieldName}
                type="number"
                min={min}
                max={max}
                step={step}
                placeholder={placeholder}
                className="field-input"
                aria-label={fullLabel}
                aria-invalid={hasError}
                aria-describedby={errorId}
                {...register(fieldName, { valueAsNumber: true })}
            />
            {hasError && (
                <p id={errorId} className="field-error">
                    {errorMessage}
                </p>
            )}
        </>
    );
}
