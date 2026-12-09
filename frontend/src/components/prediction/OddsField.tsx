import { FieldLabel } from '@/components/prediction/field/FieldLabel';
import { FieldInput } from '@/components/prediction/field/FieldInput';
import { FieldError } from '@/components/prediction/field/FieldError';
import type { FieldProps } from '@/types/field-props';

export function OddsField({ fieldName }: FieldProps) {
    return (
        <div className="space-y-1.5">
            <FieldLabel fieldName={fieldName} />
            <FieldInput fieldName={fieldName} />
            <FieldError fieldName={fieldName} />
        </div>
    );
}
