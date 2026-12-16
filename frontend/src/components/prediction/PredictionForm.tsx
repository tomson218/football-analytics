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

    const hasError = prediction.isError;
    const hasResult = prediction.isSuccess;

    const submitOdds = (odds: OddsPredictionRequest) => prediction.mutate(odds);

    // clear the result and put the default values back into the form
    const startNewPrediction = () => {
        prediction.reset();
        oddsForm.reset();
    };

    return (
        <Card className="prediction-card">
            <CardHeader className="prediction-card-header">
                <span className="prediction-card-icon">
                    <Target size={20} />
                </span>
                <hgroup>
                    <CardTitle className="prediction-card-title">Home No Lose Predictor</CardTitle>
                    <CardDescription className="prediction-card-subtitle">
                        CatBoost 6-feature model — top 6 features by importance, AUC 0.72
                    </CardDescription>
                </hgroup>
            </CardHeader>

            <CardContent className="prediction-card-content">
                <FormProvider {...oddsForm}>
                    <OddsForm isPending={prediction.isPending} onSubmit={submitOdds} />
                </FormProvider>

                {hasError && (
                    <p role="alert" className="prediction-error">
                        <Plane size={14} />
                        {prediction.error.message}
                    </p>
                )}

                {hasResult && (
                    <>
                        <ResultDisplay prediction={prediction.data} />
                        <Button variant="outline" className="new-prediction-button" onClick={startNewPrediction}>
                            New Prediction
                        </Button>
                    </>
                )}
            </CardContent>
        </Card>
    );
}
