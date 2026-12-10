import type { ReactNode } from 'react';
import { FormProvider } from 'react-hook-form';
import { useOddsForm } from '@/hooks/use-odds-form';
import { QueryProvider } from './QueryProvider';

export function OddsFormProvider({ children }: { children: ReactNode }) {
    const oddsForm = useOddsForm();

    return (
        <QueryProvider>
            <FormProvider {...oddsForm}>{children}</FormProvider>
        </QueryProvider>
    );
}
