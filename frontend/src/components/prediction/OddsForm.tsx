import { useFormContext } from 'react-hook-form';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { Button } from '@/components/ui/Button';
import { Spinner } from '@/components/ui/Spinner';
import { OddsField } from '@/components/prediction/OddsField';
import type { FieldName } from '@/types/field-name';

const oddsGroups: { title: string; hint: string; fieldNames: FieldName[] }[] = [
    { title: 'Average odds', hint: 'across bookmakers', fieldNames: ['odd_home', 'odd_away'] },
    { title: 'Highest odds', hint: 'the best price found', fieldNames: ['max_home', 'max_draw', 'max_away'] },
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
            {oddsGroups.map(({ title, hint, fieldNames }) => (
                <fieldset key={title}>
                    <legend className="odds-legend">
                        {title} <span className="odds-hint">{hint}</span>
                    </legend>
                    <ul className="odds-row">
                        {fieldNames.map((fieldName) => (
                            <li key={fieldName}>
                                <OddsField fieldName={fieldName} />
                            </li>
                        ))}
                    </ul>
                </fieldset>
            ))}

            <fieldset>
                <legend className="odds-legend">Asian handicap</legend>
                <section className="handicap-row">
                    <section>
                        <OddsField fieldName="handi_size" />
                    </section>
                    <p className="handicap-hint">
                        Goals added to the home score. Negative when the home team is the favourite.
                    </p>
                </section>
            </fieldset>

            <footer className="odds-actions">
                <Button type="submit" className="predict-button" disabled={isPending}>
                    {/* aria-hidden: the button text already says it is loading */}
                    {isPending && <Spinner aria-hidden />}
                    {submitText}
                </Button>
                <p className="odds-note">The % beside a field is its share of influence on the model.</p>
            </footer>
        </form>
    );
}
