import { Brand } from '@/components/layout/header/Brand';
import { NavigationLinks } from '@/components/layout/header/NavigationLinks';

export function Header() {
    return (
        <header className="sticky top-0 z-50 w-full border-b border-white/20 bg-white/80 backdrop-blur-md shadow-sm">
            <nav className="max-w-6xl mx-auto flex items-center justify-between px-6 py-3" aria-label="Main navigation">
                <Brand />
                <NavigationLinks />
            </nav>
        </header>
    );
}
