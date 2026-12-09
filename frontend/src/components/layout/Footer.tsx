import { AboutSection } from '@/components/layout/footer/AboutSection';
import { TechStackSection } from '@/components/layout/footer/TechStackSection';
import { DataSection } from '@/components/layout/footer/DataSection';
import { FooterBottomBar } from '@/components/layout/footer/FooterBottomBar';

export function Footer() {
    return (
        <footer className="w-full border-t border-slate-200 bg-white/80 backdrop-blur-sm mt-auto" role="contentinfo">
            <div className="max-w-6xl mx-auto px-6 py-6">
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 mb-6">
                    <AboutSection />
                    <TechStackSection />
                    <DataSection />
                </div>
                <FooterBottomBar />
            </div>
        </footer>
    );
}
