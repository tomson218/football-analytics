import { Plane } from 'lucide-react';

export function ErrorMessage({ message }: { message: string }) {
    return (
        <p
            role="alert"
            className="mt-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600 flex items-center gap-2"
        >
            <Plane size={14} />
            {message}
        </p>
    );
}
