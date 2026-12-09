import { GitBranch } from 'lucide-react';
import { FooterSection } from '@/components/layout/footer/FooterSection';

export function TechStackSection() {
    return (
        <FooterSection title="Tech Stack" icon={GitBranch}>
            <ul className="text-xs text-slate-500 space-y-1">
                <li>React 19 + TypeScript + Vite</li>
                <li>FastAPI + CatBoost + MySQL</li>
                <li>Data Warehouse (Star Schema)</li>
            </ul>
        </FooterSection>
    );
}
