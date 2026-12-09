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

    const { label, icon: Icon, step, placeholder } = fieldConfig[fieldName];
    const { min, max } = getOddsLimits(fieldName);

    // the importance comes from the API, so it can be missing
    const importancePercent = importance?.[fieldName];
    const hasImportance = importancePercent !== undefined;
    const errorMessage = formState.errors[fieldName]?.message;

    return (
        <>
            <Label htmlFor={fieldName} className="flex items-center gap-1.5 text-xs font-medium text-slate-600">
                <Icon size={14} />
                {label}
                {hasImportance ? (
                    <span className="text-[10px] font-medium text-indigo-500 bg-indigo-50 px-1.5 py-0.5 rounded">
                        {importancePercent}%
                    </span>
                ) : null}
            </Label>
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
            {errorMessage ? <p className="text-xs text-red-500">{errorMessage}</p> : null}
        </>
    );
}
