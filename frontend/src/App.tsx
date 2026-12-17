import { Header } from './components/layout/Header';
import { Footer } from './components/layout/Footer';
import { PredictionForm } from './components/prediction/PredictionForm';

function App() {
    return (
        <>
            <Header />
            <main className="page-main">
                <PredictionForm />
            </main>
            <Footer />
        </>
    );
}

export default App;
