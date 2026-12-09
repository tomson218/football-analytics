import { BarChart3 } from 'lucide-react';
import { formatPercent } from '@/lib/utils';
import type { ProbabilityProps } from '@/types/probability-props';

export function ImpliedProbabilityCard({ probability }: ProbabilityProps) {
    return (
        <div className="rounded-xl border bg-white p-4 text-center shadow-sm">
            <dt className="flex items-center justify-center gap-1.5 mb-1">
                <BarChart3 size={14} className="text-muted-foreground" />
                <p className="text-xs font-medium text-muted-foreground">Implied Probability</p>
            </dt>
            <dd className="text-xl font-bold text-slate-800">{formatPercent(probability)}%</dd>
        </div>
    );
}
