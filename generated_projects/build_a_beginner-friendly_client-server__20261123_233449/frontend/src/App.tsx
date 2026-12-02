import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import CalculatorPage from "./pages/CalculatorPage";
import "./styles/calculator.css";

const NotFound: React.FC = () => (
  <section aria-label="Not Found">
    <h2>Page Not Found</h2>
    <p>The page you are looking for does not exist.</p>
  </section>
);

const App: React.FC = () => {
  return (
    <Router>
      <div className="app">
        <header className="app-header">
          <h1>Calculator</h1>
        </header>
        <main className="app-main" aria-live="polite">
          <Routes>
            <Route path="/" element={<CalculatorPage />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>
        <footer className="app-footer">
          <p>&copy; 2026 Calculator App</p>
        </footer>
      </div>
    </Router>
  );
};

export default App;
