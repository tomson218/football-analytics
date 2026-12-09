import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function cn(...inputs: ClassValue[]) {
    return twMerge(clsx(inputs));
}

export function isDefined<T>(value: T): value is NonNullable<T> {
    return value != null;
}

export function formatPercent(fraction: number) {
    return (fraction * 100).toFixed(1);
}

export function getCurrentYear() {
    return new Date().getFullYear();
}
