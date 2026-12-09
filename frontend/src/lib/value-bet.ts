export function getValueBetColor(isValueBet: boolean) {
    return isValueBet ? 'text-emerald-600' : 'text-red-500';
}

export function getValueBetLabel(isValueBet: boolean) {
    return isValueBet ? '✓ Yes' : '✗ No';
}
