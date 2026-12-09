import { Brain } from 'lucide-react';
import { useModelMetrics } from '@/api/queries/use-model-metrics';
import { formatModelAuc } from '@/components/layout/footer-text';

export function ModelAuc() {
    const { data: modelMetrics } = useModelMetrics();

    return (
        <p className="flex items-center gap-3 text-xs text-slate-400">
            <span className="flex items-center gap-1">
                <Brain size={12} />
                Model AUC: {formatModelAuc(modelMetrics)}
            </span>
        </p>
    );
}
