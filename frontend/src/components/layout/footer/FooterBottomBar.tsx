import { getCurrentYear } from '@/lib/utils';
import { ModelAuc } from '@/components/layout/footer/ModelAuc';

export function FooterBottomBar() {
    return (
        <section
            aria-label="Copyright and model information"
            className="border-t border-slate-100 pt-4 flex flex-col sm:flex-row items-center justify-between gap-2"
        >
            <p className="text-xs text-slate-400">
                © {getCurrentYear()} Football Analytics. Built with React, FastAPI & CatBoost.
            </p>
            <ModelAuc />
        </section>
    );
}
