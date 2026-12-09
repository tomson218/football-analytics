import { BarChart3, Target } from 'lucide-react';
import type { OddsPredictionResponse } from '@/api/generated/types.gen';
import { formatPercent } from '@/lib/utils';

const smallCard = 'rounded-xl border bg-white p-4 text-center shadow-sm';
const smallCardTitle = 'flex items-center justify-center gap-1.5 mb-1 text-xs font-medium text-muted-foreground';

export function ResultDisplay({ prediction }: { prediction: OddsPredictionResponse }) {
    const probability = formatPercent(prediction.probability);
    const impliedProbability = formatPercent(prediction.implied_probability);
    const valueBetText = prediction.is_value_bet ? '✓ Yes' : '✗ No';
    const valueBetColor = prediction.is_value_bet ? 'text-emerald-600' : 'text-red-500';

    return (
        <section
            className="mt-6 space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500"
            aria-label="Prediction result"
        >
            <article className="rounded-xl border-2 border-indigo-200 bg-gradient-to-br from-indigo-50 via-white to-blue-50 p-6 text-center shadow-lg">
                <header className="flex items-center justify-center gap-2 mb-3">
                    <Target className="text-indigo-600" size={20} />
                    <h3 className="text-sm font-medium text-indigo-700">P(Home No Lose)</h3>
                </header>
                <p className="text-5xl font-extrabold tracking-tight bg-gradient-to-r from-indigo-600 to-blue-600 bg-clip-text text-transparent">
                    {probability}%
                </p>
                {/* progress bar */}
                <figure
                    role="img"
                    className="mt-4 h-3 w-full rounded-full bg-indigo-100 overflow-hidden"
                    aria-label={`Probability: ${probability}%`}
                >
                    <span
                        className="block h-full rounded-full bg-gradient-to-r from-indigo-500 to-blue-500 transition-all duration-700 ease-out"
                        style={{ width: `${prediction.probability * 100}%` }}
                    />
                </figure>
            </article>

            <section className="grid grid-cols-2 gap-3">
                <article className={smallCard}>
                    <h3 className={smallCardTitle}>
                        <BarChart3 size={14} />
                        Implied Probability
                    </h3>
                    <p className="text-xl font-bold text-slate-800">{impliedProbability}%</p>
                </article>
                <article className={smallCard}>
                    <h3 className={smallCardTitle}>Value Bet</h3>
                    <p className={`text-xl font-bold ${valueBetColor}`}>{valueBetText}</p>
                </article>
            </section>
        </section>
    );
}
