import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { api } from '@/api';
import { mockGet } from '@/test/mock-api';
import { QueryProvider } from '@/test/QueryProvider';
import { Footer } from './Footer';

const getListItems = () => screen.getAllByRole('listitem').map((item) => item.textContent);

describe('Footer', () => {
    describe('when the API responds', () => {
        it('shows the dataset from the API', async () => {
            mockGet();
            render(<Footer />, { wrapper: QueryProvider });
            await screen.findByText(/matches •/);

            const result = getListItems();
            const expected = [`${(8621).toLocaleString()} matches • 5 leagues`, 'Seasons 2020/21 – 2024/25'];

            expect(result).toEqual(expect.arrayContaining(expected));
        });

        it('shows the AUC from the API', async () => {
            mockGet();
            render(<Footer />, { wrapper: QueryProvider });

            const result = (await screen.findByText(/Model AUC: 0/)).textContent;
            const expected = 'Model AUC: 0.72';

            expect(result).toBe(expected);
        });
    });

    describe('when the API is down', () => {
        it('stays usable when the API is down', () => {
            vi.spyOn(api, 'get').mockRejectedValue(new Error('Network Error'));
            render(<Footer />, { wrapper: QueryProvider });

            const result = screen.getByText(/Model AUC/).textContent;
            const expected = 'Model AUC: —';

            expect(result).toBe(expected);
        });
    });

    describe('links', () => {
        it('links safely to the dataset', () => {
            mockGet();
            render(<Footer />, { wrapper: QueryProvider });

            const result = screen.getByRole('link', { name: 'Kaggle Dataset' }).getAttribute('rel');
            const expected = 'noopener noreferrer';

            expect(result).toBe(expected);
        });
    });
});
