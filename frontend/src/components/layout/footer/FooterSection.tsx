import type { ReactNode } from 'react';
import type { LucideIcon } from 'lucide-react';

interface FooterSectionProps {
    title: string;
    icon: LucideIcon;
    children: ReactNode;
}

export function FooterSection({ title, icon: Icon, children }: FooterSectionProps) {
    return (
        <section>
            <h2 className="flex items-center gap-2 text-sm font-semibold text-slate-700 mb-2">
                <Icon size={14} className="text-indigo-500" />
                {title}
            </h2>
            {children}
        </section>
    );
}
