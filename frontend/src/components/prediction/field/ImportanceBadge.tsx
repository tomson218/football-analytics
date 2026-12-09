import { useFeatureImportance } from '@/api/queries/use-feature-importance';
import { isDefined } from '@/lib/utils';
import type { FieldProps } from '@/types/field-props';

export function ImportanceBadge({ fieldName }: FieldProps) {
    const { data: importance } = useFeatureImportance();
    const importancePercent = importance?.[fieldName];

    const hasImportance = isDefined(importancePercent);

    return hasImportance ? (
        <span className="text-[10px] font-medium text-indigo-500 bg-indigo-50 px-1.5 py-0.5 rounded">
            {importancePercent}%
        </span>
    ) : null;
}
