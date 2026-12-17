import { BarChart3, Target, TrendingUp, type LucideIcon } from 'lucide-react';
import { useFormContext } from 'react-hook-form';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { Button } from '@/components/ui/Button';
import { Spinner } from '@/components/ui/Spinner';
import { OddsField } from '@/components/prediction/OddsField';
import type { FieldName } from '@/types/field-name';

const oddsGroups: { title: string; Icon: LucideIcon; fieldNames: FieldName[] }[] = [
    { title: 'Average Odds', Icon: BarChart3, fieldNames: ['odd_home', 'odd_away'] },
    { title: 'Max Odds', Icon: TrendingUp, fieldNames: ['max_home', 'max_draw', 'max_away'] },
];

interface OddsFormProps {
    isPending: boolean;
    onSubmit: (odds: OddsPredictionRequest) => void;
}

export function OddsForm({ isPending, onSubmit }: OddsFormProps) {
    const { handleSubmit } = useFormContext<OddsPredictionRequest>();

    const submitText = isPending ? 'Predicting...' : 'Predict';

    return (
        // noValidate: the browser would block the submit on min/max before Zod could show its messages
        <form noValidate onSubmit={handleSubmit(onSubmit)} className="odds-form">
            <section aria-label="Bookmaker odds" className="odds-groups">
                {oddsGroups.map(({ title, Icon, fieldNames }) => (
                    <fieldset key={title} className="odds-group">
                        <legend className="odds-legend">
                            <Icon size={12} />
                            {title}
                        </legend>
                        <ul className="odds-list">
                            {fieldNames.map((fieldName) => (
                                <li key={fieldName} className="odds-field">
                                    <OddsField fieldName={fieldName} />
                                </li>
                            ))}
                        </ul>
                    </fieldset>
                ))}
            </section>

            <section aria-label="Asian Handicap" className="odds-handicap">
                <OddsField fieldName="handi_size" />
            </section>

            <footer className="odds-actions">
                <Button type="submit" className="predict-button" disabled={isPending}>
                    {/* aria-hidden: the button text already says it is loading */}
                    {isPending ? <Spinner aria-hidden /> : <Target size={16} />}
                    {submitText}
                </Button>
            </footer>
        </form>
    );
}
