import { BarChart3, Brain, Database, GitBranch } from 'lucide-react';
import { useDataStats } from '@/api/queries/use-data-stats';
import { useModelMetrics } from '@/api/queries/use-model-metrics';

const sectionList = 'text-xs text-slate-500 space-y-1';
const sectionTitle = 'flex items-center gap-2 text-sm font-semibold text-slate-700 mb-2';

export function Footer() {
    const { data: dataStats } = useDataStats();
    const { data: modelMetrics } = useModelMetrics();

    // show a dash until the API answers (or if it is down)
    let datasetSize = '—';
    let seasons = '—';
    if (dataStats) {
        datasetSize = `${dataStats.total_matches.toLocaleString()} matches • ${dataStats.total_leagues} leagues`;
        seasons = `Seasons ${dataStats.season_start} – ${dataStats.season_end}`;
    }
    const modelAuc = modelMetrics?.test_auc ?? '—';

    return (
        <footer className="w-full border-t border-slate-200 bg-white/80 backdrop-blur-sm mt-auto px-6 py-6">
            <section className="page-width grid grid-cols-1 sm:grid-cols-3 gap-6 mb-6">
                <section>
                    <h2 className={sectionTitle}>
                        <BarChart3 size={14} className="text-indigo-500" />
                        Football Analytics
                    </h2>
                    <p className="text-xs text-slate-500 leading-relaxed">
                        Predict home team no-lose probability using CatBoost ML model trained on football match data
                        from top European leagues.
                    </p>
                </section>

                <section>
                    <h2 className={sectionTitle}>
                        <GitBranch size={14} className="text-indigo-500" />
                        Tech Stack
                    </h2>
                    <ul className={sectionList}>
                        <li>React 19 + TypeScript + Vite</li>
                        <li>FastAPI + CatBoost + MySQL</li>
                        <li>Data Warehouse (Star Schema)</li>
                    </ul>
                </section>

                <section>
                    <h2 className={sectionTitle}>
                        <Database size={14} className="text-indigo-500" />
                        Data
                    </h2>
                    <ul className={sectionList}>
                        <li>{datasetSize}</li>
                        <li>{seasons}</li>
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
                </section>
            </section>

            <section
                aria-label="Copyright and model information"
                className="page-width border-t border-slate-100 pt-4 flex flex-col sm:flex-row items-center justify-between gap-2"
            >
                <p className="text-xs text-slate-400">
                    © {new Date().getFullYear()} Football Analytics. Built with React, FastAPI & CatBoost.
                </p>
                <p className="flex items-center gap-1 text-xs text-slate-400">
                    <Brain size={12} />
                    Model AUC: {modelAuc}
                </p>
            </section>
        </footer>
    );
}
