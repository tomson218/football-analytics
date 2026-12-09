import { BarChart3, Target, TrendingUp } from 'lucide-react';
import { useFormContext } from 'react-hook-form';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { Button } from '@/components/ui/Button';
import { Spinner } from '@/components/ui/Spinner';
import { OddsField } from '@/components/prediction/OddsField';
import type { FieldName } from '@/types/field-name';

const averageOddsFields: FieldName[] = ['odd_home', 'odd_away'];
const maxOddsFields: FieldName[] = ['max_home', 'max_draw', 'max_away'];

const legendClass =
    'w-full flex items-center gap-2 pb-2 border-b border-slate-200 text-xs font-semibold uppercase tracking-wider text-slate-500';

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
                <fieldset className="min-w-0 space-y-3">
                    <legend className={legendClass}>
                        <BarChart3 size={12} />
                        Average Odds
                    </legend>
                    <ul className="space-y-3">
                        {averageOddsFields.map((fieldName) => (
                            <li key={fieldName} className="space-y-1.5">
                                <OddsField fieldName={fieldName} />
                            </li>
                        ))}
                    </ul>
                </fieldset>

                <fieldset className="min-w-0 space-y-3">
                    <legend className={legendClass}>
                        <TrendingUp size={12} />
                        Max Odds
                    </legend>
                    <ul className="space-y-3">
                        {maxOddsFields.map((fieldName) => (
                            <li key={fieldName} className="space-y-1.5">
                                <OddsField fieldName={fieldName} />
                            </li>
                        ))}
                    </ul>
                </fieldset>
            </section>

            <section aria-label="Asian Handicap" className="max-w-md mx-auto sm:max-w-none space-y-1.5">
                <OddsField fieldName="handi_size" />
            </section>

            <footer className="max-w-md mx-auto sm:max-w-none">
                <Button
                    type="submit"
                    className="w-full h-11 text-base font-semibold bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-700 hover:to-blue-700 shadow-lg shadow-indigo-200 transition-all duration-200"
                    disabled={isPending}
                >
                    {isPending ? (
                        <>
                            <Spinner size={16} />
                            Predicting...
                        </>
                    ) : (
                        <>
                            <Target size={16} />
                            Predict
                        </>
                    )}
                </Button>
            </footer>
        </form>
    );
}
