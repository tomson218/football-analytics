import { useFeatureImportance } from '@/api/queries/use-feature-importance';
import { isDefined } from '@/lib/utils';
import type { FieldProps } from '@/types/field-props';

export function ImportanceBadge({ name }: FieldProps) {
  const { data: importance } = useFeatureImportance();
  const percent = importance?.[name];

  const hasImportance = isDefined(percent);

  return hasImportance ? (
    <span className="text-[10px] font-medium text-indigo-500 bg-indigo-50 px-1.5 py-0.5 rounded">
      {percent}%
    </span>
  ) : null;
}
