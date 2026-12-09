import type { OddsPredictionResponse } from '@/api/generated/types.gen';
import { ProbabilityCard } from '@/components/prediction/result/ProbabilityCard';
import { ImpliedProbabilityCard } from '@/components/prediction/result/ImpliedProbabilityCard';
import { ValueBetCard } from '@/components/prediction/result/ValueBetCard';

interface ResultDisplayProps {
    prediction: OddsPredictionResponse;
}

export function ResultDisplay({ prediction }: ResultDisplayProps) {
    return (
        <section
            className="mt-6 space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500"
            aria-label="Prediction result"
        >
            <ProbabilityCard probability={prediction.probability} />
            <dl className="grid grid-cols-2 gap-3">
                <ImpliedProbabilityCard probability={prediction.implied_probability} />
                <ValueBetCard isValueBet={prediction.is_value_bet} />
            </dl>
        </section>
    );
}
