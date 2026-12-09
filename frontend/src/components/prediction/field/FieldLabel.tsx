import { Label } from '@/components/ui/Label';
import { fieldConfig } from '@/components/prediction/field-config';
import { ImportanceBadge } from '@/components/prediction/field/ImportanceBadge';
import type { FieldProps } from '@/types/field-props';

export function FieldLabel({ fieldName }: FieldProps) {
    const { label, icon: Icon } = fieldConfig[fieldName];

    return (
        <Label htmlFor={fieldName} className="flex items-center gap-1.5 text-xs font-medium text-slate-600">
            <Icon size={14} />
            {label}
            <ImportanceBadge fieldName={fieldName} />
        </Label>
    );
}
