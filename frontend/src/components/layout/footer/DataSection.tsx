import { Database } from 'lucide-react';
import { useDataStats } from '@/api/queries/use-data-stats';
import { formatDatasetSize, formatSeasonRange } from '@/components/layout/footer-text';
import { FooterSection } from '@/components/layout/footer/FooterSection';

export function DataSection() {
    const { data: dataStats } = useDataStats();

    return (
        <FooterSection title="Data" icon={Database}>
            <ul className="text-xs text-slate-500 space-y-1">
                <li>{formatDatasetSize(dataStats)}</li>
                <li>{formatSeasonRange(dataStats)}</li>
                <li>
                    <a
                        href="https://www.kaggle.com/datasets/adamgbor/club-football-match-data-2000-2025"
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-indigo-500 hover:text-indigo-700 underline"
                    >
                        Kaggle Dataset
                    </a>
                </li>
            </ul>
        </FooterSection>
    );
}
