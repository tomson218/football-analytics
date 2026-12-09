import { Globe } from 'lucide-react';

export function NavigationLinks() {
    return (
        <ul className="flex items-center gap-4">
            <li>
                <a
                    href="https://github.com"
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-800 transition-colors"
                >
                    <Globe size={16} />
                    <span className="hidden sm:inline">GitHub</span>
                </a>
            </li>
        </ul>
    );
}
