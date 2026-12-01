import { Label } from '@/components/ui/Label';
import { fieldConfig } from '@/components/prediction/field-config';
import { ImportanceBadge } from '@/components/prediction/field/ImportanceBadge';
import type { FieldProps } from '@/types/field-props';

export function FieldLabel({ name }: FieldProps) {
  const { label, icon: Icon } = fieldConfig[name];

  return (
    <Label htmlFor={name} className="flex items-center gap-1.5 text-xs font-medium text-slate-600">
      <Icon size={14} />
      {label}
      <ImportanceBadge name={name} />
    </Label>
  );
}
