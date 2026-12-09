import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { Button } from './Button';

describe('Button', () => {
    describe('click', () => {
        it.each([
            [false, 1],
            [true, 0],
        ])('when disabled is %s a click calls the handler %d times', async (isDisabled, expected) => {
            const handleClick = vi.fn();
            render(
                <Button disabled={isDisabled} onClick={handleClick}>
                    Save
                </Button>,
            );
            await userEvent.click(screen.getByRole('button', { name: 'Save' }));

            const result = handleClick.mock.calls.length;

            expect(result).toBe(expected);
        });
    });

    describe('asChild', () => {
        it('renders as its child when asked to', () => {
            const { container } = render(
                <Button asChild>
                    <a href="/docs">Docs</a>
                </Button>,
            );

            const result = container.firstElementChild?.tagName;
            const expected = 'A';

            expect(result).toBe(expected);
        });
    });
});
