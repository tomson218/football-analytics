import { Target } from 'lucide-react';
import { CardHeader, CardDescription, CardTitle } from '@/components/ui/Card';

export function FormHeader() {
    return (
        <CardHeader className="pb-4">
            <div className="flex items-center gap-3 rounded-xl bg-gradient-to-r from-indigo-600 to-blue-600 p-5 -mx-5 -mt-5 mb-5 shadow-md">
                <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20 backdrop-blur-sm">
                    <Target className="text-white" size={20} />
                </span>
                <hgroup>
                    <CardTitle className="text-white text-lg">Home No Lose Predictor</CardTitle>
                    <CardDescription className="text-indigo-100 text-xs mt-0.5">
                        CatBoost 6-feature model — top 6 features by importance, AUC 0.72
                    </CardDescription>
                </hgroup>
            </div>
        </CardHeader>
    );
}
