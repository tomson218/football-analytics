import type { LucideIcon } from 'lucide-react';
import { OddsField } from '@/components/prediction/OddsField';
import type { FieldName } from '@/types/field-name';

interface OddsColumnProps {
    label: string;
    icon: LucideIcon;
    fieldNames: FieldName[];
}

export function OddsColumn({ fieldNames, label, icon: Icon }: OddsColumnProps) {
    return (
        <fieldset className="min-w-0 space-y-3">
            <legend className="w-full flex items-center gap-2 pb-2 border-b border-slate-200">
                <span className="text-slate-500">
                    <Icon size={12} />
                </span>
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{label}</span>
            </legend>
            <ul className="space-y-3">
                {fieldNames.map((fieldName) => (
                    <li key={fieldName}>
                        <OddsField fieldName={fieldName} />
                    </li>
                ))}
            </ul>
        </fieldset>
    );
}
