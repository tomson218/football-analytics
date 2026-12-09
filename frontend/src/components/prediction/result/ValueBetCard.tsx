import { getValueBetColor, getValueBetLabel } from '@/lib/value-bet';

export function ValueBetCard({ isValueBet }: { isValueBet: boolean }) {
    return (
        <div className="rounded-xl border bg-white p-4 text-center shadow-sm">
            <dt className="flex items-center justify-center gap-1.5 mb-1">
                <p className="text-xs font-medium text-muted-foreground">Value Bet</p>
            </dt>
            <dd className={`text-xl font-bold ${getValueBetColor(isValueBet)}`}>{getValueBetLabel(isValueBet)}</dd>
        </div>
    );
}
