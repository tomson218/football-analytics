import { TrendingUp, Home, Shuffle, Plane, MinusCircle, type LucideIcon } from 'lucide-react';
import type { FieldName } from '@/types/field-name';

interface FieldConfig {
    label: string;
    icon: LucideIcon;
    step: string;
    placeholder: string;
}

// Labels, icons and input hints for each form field
export const fieldConfig: Record<FieldName, FieldConfig> = {
    odd_home: {
        label: 'Odd Home',
        icon: Home,
        step: '0.01',
        placeholder: '1.85',
    },
    odd_away: {
        label: 'Odd Away',
        icon: Plane,
        step: '0.01',
        placeholder: '4.20',
    },
    max_home: {
        label: 'Max Home',
        icon: TrendingUp,
        step: '0.01',
        placeholder: '1.90',
    },
    max_draw: {
        label: 'Max Draw',
        icon: Shuffle,
        step: '0.01',
        placeholder: '3.50',
    },
    max_away: {
        label: 'Max Away',
        icon: TrendingUp,
        step: '0.01',
        placeholder: '4.30',
    },
    handi_size: {
        label: 'Handi Size',
        icon: MinusCircle,
        step: '0.1',
        placeholder: '-0.3',
    },
};
