import { useDataStats } from '@/api/queries/use-data-stats';
import { useModelMetrics } from '@/api/queries/use-model-metrics';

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
        <footer className="site-footer">
            <section className="footer-columns">
                <section>
                    <h2 className="footer-title">Football Analytics</h2>
                    <p>
                        A CatBoost model trained on matches from top European leagues predicts whether the home team
                        avoids defeat.
                    </p>
                </section>

                <section>
                    <h2 className="footer-title">Tech Stack</h2>
                    <ul>
                        <li>React 19 + TypeScript + Vite</li>
                        <li>FastAPI + CatBoost + MySQL</li>
                        <li>Data Warehouse (Star Schema)</li>
                    </ul>
                </section>

                <section>
                    <h2 className="footer-title">Data</h2>
                    <ul>
                        <li>{datasetSize}</li>
                        <li>{seasons}</li>
                        <li>
                            <a
                                href="https://www.kaggle.com/datasets/adamgbor/club-football-match-data-2000-2025"
                                target="_blank"
                                rel="noopener noreferrer"
                                className="footer-link"
                            >
                                Kaggle Dataset
                            </a>
                        </li>
                    </ul>
                </section>
            </section>

            <section aria-label="Copyright and model information" className="footer-bottom">
                <p>© {new Date().getFullYear()} Football Analytics. Built with React, FastAPI & CatBoost.</p>
                <p>Model AUC: {modelAuc}</p>
            </section>
        </footer>
    );
}
