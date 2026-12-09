import { OddsColumn } from '@/components/prediction/OddsColumn';
import { BarChart3, TrendingUp } from 'lucide-react';
import { useFormContext } from 'react-hook-form';
import { OddsField } from '@/components/prediction/OddsField';
import { SubmitButton } from '@/components/prediction/SubmitButton';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';

interface OddsFormProps {
    isPending: boolean;
    onSubmit: (odds: OddsPredictionRequest) => void;
}

export function OddsForm({ isPending, onSubmit }: OddsFormProps) {
    const { handleSubmit } = useFormContext<OddsPredictionRequest>();

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            <section
                aria-label="Bookmaker odds"
                className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-md mx-auto sm:max-w-none"
            >
                <OddsColumn fieldNames={['odd_home', 'odd_away']} label="Average Odds" icon={BarChart3} />
                <OddsColumn fieldNames={['max_home', 'max_draw', 'max_away']} label="Max Odds" icon={TrendingUp} />
            </section>
            <section aria-label="Asian Handicap" className="max-w-md mx-auto sm:max-w-none">
                <OddsField fieldName="handi_size" />
            </section>
            <footer className="max-w-md mx-auto sm:max-w-none">
                <SubmitButton isPending={isPending} />
            </footer>
        </form>
    );
}
