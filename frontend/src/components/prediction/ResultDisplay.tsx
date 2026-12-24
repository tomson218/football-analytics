import type { OddsPredictionResponse } from '@/api/generated/types.gen';
import { formatPercent } from '@/lib/utils';

export function ResultDisplay({ prediction }: { prediction: OddsPredictionResponse }) {
    const probability = formatPercent(prediction.probability);
    const impliedProbability = formatPercent(prediction.implied_probability);
    const valueBetText = prediction.is_value_bet ? 'Yes' : 'No';

    return (
        <section aria-label="Prediction result">
            <article>
                <h3 className="answer-title">Home win or draw</h3>
                <p className="result-probability">{probability}%</p>
                <figure role="img" className="mosaic-bar" aria-label={`Probability: ${probability}%`}>
                    <span style={{ width: `${probability}%` }} />
                </figure>
            </article>

            <section className="result-facts">
                <article className="result-fact">
                    <h3>Home win or draw, from the best odds</h3>
                    <p className="result-fact-value">{impliedProbability}%</p>
                </article>
                <article className="result-fact">
                    <h3>Value bet</h3>
                    <p className="result-fact-value">{valueBetText}</p>
                </article>
            </section>
            <p className="result-note">
                A value bet means the model gives a higher chance than the best odds for a home win and a draw. It is
                not betting advice.
            </p>
        </section>
    );
}
