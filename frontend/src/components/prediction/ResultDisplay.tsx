import type { OddsPredictionResponse } from '@/api/generated/types.gen';
import { ProbabilityCard } from '@/components/prediction/result/ProbabilityCard';
import { ImpliedProbabilityCard } from '@/components/prediction/result/ImpliedProbabilityCard';
import { ValueBetCard } from '@/components/prediction/result/ValueBetCard';

interface ResultDisplayProps {
  data: OddsPredictionResponse;
}

export function ResultDisplay({
  data: { probability, implied_probability, is_value_bet },
}: ResultDisplayProps) {
  return (
    <section
      className="mt-6 space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500"
      aria-label="Prediction result"
    >
      <ProbabilityCard probability={probability} />
      <dl className="grid grid-cols-2 gap-3">
        <ImpliedProbabilityCard probability={implied_probability} />
        <ValueBetCard isValueBet={is_value_bet} />
      </dl>
    </section>
  );
}
