import type { z } from 'zod';

// Short messages: each one stands under its own field, in a narrow column
export function getOddsError(issue: z.core.$ZodRawIssue) {
    switch (issue.code) {
        case 'too_small':
            return `At least ${issue.minimum}`;
        case 'too_big':
            return `At most ${issue.maximum}`;
        default:
            return 'Enter a number';
    }
}
