import { BarChart3, Globe } from 'lucide-react';

export function Header() {
    return (
        <header className="site-header">
            <nav className="site-nav" aria-label="Main navigation">
                <hgroup className="site-brand">
                    <h1 className="site-title">
                        <BarChart3 size={24} />
                        Football Analytics
                    </h1>
                    <p className="site-badge">Prediction</p>
                </hgroup>
                <ul className="site-links">
                    <li>
                        <a href="https://github.com" target="_blank" rel="noopener noreferrer" className="site-link">
                            <Globe size={16} />
                            <span>GitHub</span>
                        </a>
                    </li>
                </ul>
            </nav>
        </header>
    );
}
