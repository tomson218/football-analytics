import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { SubmitButton } from './SubmitButton';

describe('SubmitButton', () => {
    it.each([
        [false, { textContent: 'Predict', disabled: false, type: 'submit' }],
        [true, { textContent: 'Predicting...', disabled: true, type: 'submit' }],
    ])('when pending is %s it is %j', (isPending, expected) => {
        render(<SubmitButton isPending={isPending} />);
        const { textContent, disabled, type } = screen.getByRole<HTMLButtonElement>('button');

        const result = { textContent, disabled, type };

        expect(result).toEqual(expected);
    });
});
