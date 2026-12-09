import { Plane, Target } from 'lucide-react';
import { FormProvider } from 'react-hook-form';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';
import { usePredictHomeNoLose } from '@/api/mutations/use-predict-home-no-lose';
import { Button } from '@/components/ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/Card';
import { useOddsForm } from '@/hooks/use-odds-form';
import { OddsForm } from './OddsForm';
import { ResultDisplay } from './ResultDisplay';

export function PredictionForm() {
    const oddsForm = useOddsForm();
    const prediction = usePredictHomeNoLose();

    const submitOdds = (odds: OddsPredictionRequest) => prediction.mutate(odds);

    // clear the result and put the default values back into the form
    const startNewPrediction = () => {
        prediction.reset();
        oddsForm.reset();
    };

    return (
        <Card className="w-full max-w-lg mx-auto shadow-xl border-0 bg-white/80 backdrop-blur-sm">
            <CardHeader className="flex-row items-center gap-3 space-y-0 rounded-xl bg-gradient-to-r from-indigo-600 to-blue-600 p-5 mb-5 shadow-md">
                <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-white/20 backdrop-blur-sm">
                    <Target className="text-white" size={20} />
                </span>
                <hgroup>
                    <CardTitle className="text-white text-lg">Home No Lose Predictor</CardTitle>
                    <CardDescription className="text-indigo-100 text-xs mt-0.5">
                        CatBoost 6-feature model — top 6 features by importance, AUC 0.72
                    </CardDescription>
                </hgroup>
            </CardHeader>

            <CardContent className="pt-0">
                <FormProvider {...oddsForm}>
                    <OddsForm isPending={prediction.isPending} onSubmit={submitOdds} />
                </FormProvider>

                {prediction.isError ? (
                    <p
                        role="alert"
                        className="mt-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600 flex items-center gap-2"
                    >
                        <Plane size={14} />
                        {prediction.error.message}
                    </p>
                ) : null}

                {prediction.isSuccess ? (
                    <>
                        <ResultDisplay prediction={prediction.data} />
                        <Button variant="outline" className="mt-4 w-full h-10" onClick={startNewPrediction}>
                            New Prediction
                        </Button>
                    </>
                ) : null}
            </CardContent>
        </Card>
    );
}
