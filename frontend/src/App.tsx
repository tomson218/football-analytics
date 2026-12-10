import { Header } from './components/layout/Header';
import { Footer } from './components/layout/Footer';
import { PredictionForm } from './components/prediction/PredictionForm';

function App() {
    return (
        <>
            <Header />
            <main className="flex-1 flex items-center justify-center p-4">
                <PredictionForm />
            </main>
            <Footer />
        </>
    );
}

export default App;
