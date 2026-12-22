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
    const isWaiting = !hasError && !hasResult;

    const submitOdds = (odds: OddsPredictionRequest) => prediction.mutate(odds);

    // clear the result and put the default values back into the form
    const startNewPrediction = () => {
        prediction.reset();
        oddsForm.reset();
    };

    return (
        <Card className="predictor">
            <CardHeader className="predictor-header">
                <CardTitle className="predictor-title">Will the home team avoid defeat?</CardTitle>
                <CardDescription className="predictor-subtitle">
                    Enter the bookmaker odds of a match. The model answers with the chance of a home win or a draw.
                </CardDescription>
            </CardHeader>

            <CardContent className="predictor-content">
                <FormProvider {...oddsForm}>
                    <OddsForm isPending={prediction.isPending} onSubmit={submitOdds} />
                </FormProvider>

                <section aria-live="polite" className="answer-panel">
                    {isWaiting && (
                        <>
                            <h3 className="answer-title">No prediction yet</h3>
                            <span aria-hidden className="mosaic-bar" />
                            <p>Fill in the odds and press Predict. The answer appears here.</p>
                        </>
                    )}

                    {hasError && (
                        <section role="alert">
                            <h3 className="answer-title">No answer from the model</h3>
                            <p>{prediction.error.message}. Check that the API is running, then press Predict again.</p>
                        </section>
                    )}

                    {hasResult && (
                        <>
                            <ResultDisplay prediction={prediction.data} />
                            <Button variant="outline" className="new-prediction-button" onClick={startNewPrediction}>
                                New prediction
                            </Button>
                        </>
                    )}
                </section>
            </CardContent>
        </Card>
    );
}
