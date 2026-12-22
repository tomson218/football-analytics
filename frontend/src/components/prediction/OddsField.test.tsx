import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { api } from '@/api';
import { mockGet } from '@/test/mock-api';
import { OddsFormProvider } from '@/test/OddsFormProvider';
import { OddsField } from './OddsField';

describe('OddsField', () => {
    describe('input', () => {
        it('connects the label with a number input that has the allowed range', () => {
            mockGet();
            render(<OddsField fieldName="odd_home" />, { wrapper: OddsFormProvider });
            const { type, min, max, step } = screen.getByLabelText<HTMLInputElement>(/Average home odds/);

            const result = { type, min, max, step };
            const expected = { type: 'number', min: '1.04', max: '26.13', step: '0.01' };

            expect(result).toEqual(expected);
        });

        it('starts at the lowest allowed value', () => {
            mockGet();
            render(<OddsField fieldName="handi_size" />, { wrapper: OddsFormProvider });

            const result = screen.getByLabelText<HTMLInputElement>(/Asian handicap/).value;
            const expected = '-3.5';

            expect(result).toBe(expected);
        });
    });

    describe('feature importance', () => {
        it.each([
            ['odd_home', '25.5%'],
            ['handi_size', '0%'],
        ] as const)('shows the importance of %s', async (fieldName, expected) => {
            mockGet();
            render(<OddsField fieldName={fieldName} />, { wrapper: OddsFormProvider });

            const result = (await screen.findByText(/%/)).textContent;

            expect(result).toBe(expected);
        });

        it('works without the importance when the API is down', () => {
            vi.spyOn(api, 'get').mockRejectedValue(new Error('Network Error'));
            const { container } = render(<OddsField fieldName="odd_home" />, {
                wrapper: OddsFormProvider,
            });

            const result = container.textContent;
            const expected = 'Home';

            expect(result).toBe(expected);
        });
    });
});
