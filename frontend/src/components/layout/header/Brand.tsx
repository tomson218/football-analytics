import { BarChart3 } from 'lucide-react';

export function Brand() {
    return (
        <hgroup className="flex items-center gap-2">
            <h1 className="flex items-center gap-2 text-lg font-bold tracking-tight text-slate-800">
                <BarChart3 className="text-indigo-600" size={24} />
                Football Analytics
            </h1>
            <p className="ml-2 text-[10px] font-semibold uppercase tracking-wider text-indigo-500 bg-indigo-50 px-2 py-0.5 rounded-full">
                Prediction
            </p>
        </hgroup>
    );
}
