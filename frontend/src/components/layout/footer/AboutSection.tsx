import { BarChart3 } from 'lucide-react';
import { FooterSection } from '@/components/layout/footer/FooterSection';

export function AboutSection() {
    return (
        <FooterSection title="Football Analytics" icon={BarChart3}>
            <p className="text-xs text-slate-500 leading-relaxed">
                Predict home team no-lose probability using CatBoost ML model trained on football match data from top
                European leagues.
            </p>
        </FooterSection>
    );
}
