import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

// 0.7412 -> "74.1"
export function formatPercent(fraction: number) {
    return (fraction * 100).toFixed(1);
}
