import type { z } from 'zod';
import { fieldConfig } from '@/components/prediction/field-config';
import type { FieldName } from '@/types/field-name';

export function getOddsError(issue: z.core.$ZodRawIssue) {
  const { label } = fieldConfig[issue.path?.[0] as FieldName];

  switch (issue.code) {
    case 'too_small':
      return `${label} must be at least ${issue.minimum}`;
    case 'too_big':
      return `${label} cannot exceed ${issue.maximum}`;
    default:
      return `${label} must be a number`;
  }
}
