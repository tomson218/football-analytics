import { BarChart3, Target } from 'lucide-react';
import type { OddsPredictionResponse } from '@/api/generated/types.gen';
import { formatPercent } from '@/lib/utils';

export function ResultDisplay({ prediction }: { prediction: OddsPredictionResponse }) {
    const probability = formatPercent(prediction.probability);
    const impliedProbability = formatPercent(prediction.implied_probability);
    const valueBetText = prediction.is_value_bet ? '✓ Yes' : '✗ No';
    const valueBetClass = prediction.is_value_bet ? 'value-bet-yes' : 'value-bet-no';

    return (
        <section className="prediction-result" aria-label="Prediction result">
            <article className="result-main">
                <header className="result-main-title">
                    <Target size={20} />
                    <h3>P(Home No Lose)</h3>
                </header>
                <p className="result-probability">{probability}%</p>
                <figure role="img" className="result-bar" aria-label={`Probability: ${probability}%`}>
                    <span style={{ width: `${probability}%` }} />
                </figure>
            </article>

            <section className="result-cards">
                <article className="result-card">
                    <h3 className="result-card-title">
                        <BarChart3 size={14} />
                        Implied Probability
                    </h3>
                    <p className="result-card-value">{impliedProbability}%</p>
                </article>
                <article className="result-card">
                    <h3 className="result-card-title">Value Bet</h3>
                    <p className={`result-card-value ${valueBetClass}`}>{valueBetText}</p>
                </article>
            </section>
        </section>
    );
}
