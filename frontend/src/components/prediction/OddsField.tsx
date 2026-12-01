import { FieldLabel } from '@/components/prediction/field/FieldLabel';
import { FieldInput } from '@/components/prediction/field/FieldInput';
import { FieldError } from '@/components/prediction/field/FieldError';
import type { FieldProps } from '@/types/field-props';

export function OddsField({ name }: FieldProps) {
  return (
    <div className="space-y-1.5">
      <FieldLabel name={name} />
      <FieldInput name={name} />
      <FieldError name={name} />
    </div>
  );
}
