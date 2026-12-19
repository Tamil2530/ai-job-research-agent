import { Routes, Route, NavLink } from "react-router-dom";
import AnalyzePage from "./pages/AnalyzePage";
import ResultsPage from "./pages/ResultsPage";
import HistoryPage from "./pages/HistoryPage";

export default function App() {
  return (
    <div className="container">
      <header className="nav">
        <h1>AI Job Research Agent</h1>
        <nav>
          <NavLink to="/" end>Analyze</NavLink>
          <NavLink to="/history">History</NavLink>
        </nav>
      </header>
      <Routes>
        <Route path="/" element={<AnalyzePage />} />
        <Route path="/results/:id" element={<ResultsPage />} />
        <Route path="/history" element={<HistoryPage />} />
      </Routes>
    </div>
  );
}