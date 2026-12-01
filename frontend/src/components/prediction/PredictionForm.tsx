import { Button } from '@/components/ui/Button';
import { FormProvider } from 'react-hook-form';
import { Card, CardContent } from '@/components/ui/Card';
import { usePredictHomeNoLose } from '@/api/mutations/use-predict-home-no-lose';
import { ErrorMessage } from './ErrorMessage';
import { FormHeader } from './FormHeader';
import { OddsForm } from './OddsForm';
import { ResultDisplay } from './ResultDisplay';
import { useOddsForm } from '@/hooks/use-odds-form';
import type { OddsPredictionRequest } from '@/api/generated/types.gen';

export function PredictionForm() {
  const form = useOddsForm();
  const {
    mutate,
    reset: resetPrediction,
    isPending,
    isError,
    isSuccess,
    error,
    data,
  } = usePredictHomeNoLose();

  const submitOdds = (odds: OddsPredictionRequest) => mutate(odds);

  const startNewPrediction = () => {
    resetPrediction();
    form.reset();
  };

  return (
    <Card className="w-full max-w-lg mx-auto shadow-xl border-0 bg-white/80 backdrop-blur-sm">
      <FormHeader />
      <CardContent className="pt-0">
        <FormProvider {...form}>
          <OddsForm isPending={isPending} onSubmit={submitOdds} />
        </FormProvider>
        {isError ? <ErrorMessage message={error.message} /> : null}
        {isSuccess ? <ResultDisplay data={data} /> : null}
        {isSuccess ? (
          <Button variant="outline" className="mt-4 w-full h-10" onClick={startNewPrediction}>
            New Prediction
          </Button>
        ) : null}
      </CardContent>
    </Card>
  );
}
