import { Target } from 'lucide-react';
import { Spinner } from '@/components/ui/Spinner';
import { Button } from '@/components/ui/Button';

export function SubmitButton({ isPending }: { isPending: boolean }) {
    return (
        <Button
            type="submit"
            className="w-full h-11 text-base font-semibold bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-700 hover:to-blue-700 shadow-lg shadow-indigo-200 transition-all duration-200"
            disabled={isPending}
        >
            {isPending ? (
                <>
                    <Spinner size={16} />
                    Predicting...
                </>
            ) : (
                <>
                    <Target size={16} />
                    Predict
                </>
            )}
        </Button>
    );
}
