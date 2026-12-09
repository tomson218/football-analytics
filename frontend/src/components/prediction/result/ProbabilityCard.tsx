import { Target } from 'lucide-react';
import { formatPercent } from '@/lib/utils';
import type { ProbabilityProps } from '@/types/probability-props';

export function ProbabilityCard({ probability }: ProbabilityProps) {
    return (
        <article className="rounded-xl border-2 border-indigo-200 bg-gradient-to-br from-indigo-50 via-white to-blue-50 p-6 text-center shadow-lg">
            <header className="flex items-center justify-center gap-2 mb-3">
                <Target className="text-indigo-600" size={20} />
                <h3 className="text-sm font-medium text-indigo-700">P(Home No Lose)</h3>
            </header>
            <p className="text-5xl font-extrabold tracking-tight bg-gradient-to-r from-indigo-600 to-blue-600 bg-clip-text text-transparent">
                {formatPercent(probability)}%
            </p>
            <figure
                role="img"
                className="mt-4 h-3 w-full rounded-full bg-indigo-100 overflow-hidden"
                aria-label={`Probability: ${formatPercent(probability)}%`}
            >
                <span
                    className="block h-full rounded-full bg-gradient-to-r from-indigo-500 to-blue-500 transition-all duration-700 ease-out"
                    style={{ width: `${probability * 100}%` }}
                />
            </figure>
        </article>
    );
}
