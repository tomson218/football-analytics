import type { FieldName } from '@/types/field-name';

interface FieldConfig {
    label: string;
    // the full name for screen readers: the visible label is short because the column and the row name the odds
    fullLabel: string;
    step: string;
    placeholder: string;
}

// Labels and input hints for each form field
export const fieldConfig: Record<FieldName, FieldConfig> = {
    odd_home: { label: 'Home', fullLabel: 'Average home odds', step: '0.01', placeholder: '1.85' },
    odd_away: { label: 'Away', fullLabel: 'Average away odds', step: '0.01', placeholder: '4.20' },
    max_home: { label: 'Home', fullLabel: 'Highest home odds', step: '0.01', placeholder: '1.90' },
    max_draw: { label: 'Draw', fullLabel: 'Highest draw odds', step: '0.01', placeholder: '3.50' },
    max_away: { label: 'Away', fullLabel: 'Highest away odds', step: '0.01', placeholder: '4.30' },
    handi_size: { label: 'Home', fullLabel: 'Asian handicap', step: '0.1', placeholder: '-0.3' },
};
