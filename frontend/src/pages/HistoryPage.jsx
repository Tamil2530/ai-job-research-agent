import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listAnalyses, deleteAnalysis } from "../api";

export default function HistoryPage() {
  const [items, setItems] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    listAnalyses().then(setItems).catch((e) => setError(e.message));
  }, []);

  async function handleDelete(id) {
    await deleteAnalysis(id);
    setItems(items.filter((a) => a.id !== id));
  }

  if (error) return <p className="error">{error}</p>;
  if (!items) return <p>Loading…</p>;
  if (items.length === 0) return <p>No analyses yet. <Link to="/">Run your first one.</Link></p>;

  return (
    <div>
      {items.map((a) => (
        <section key={a.id} className="card row between">
          <div>
            <Link to={`/results/${a.id}`}>
              <strong>{a.best_match_title || "No successful match"}</strong>
            </Link>
            <div className="muted">{new Date(a.created_at + "Z").toLocaleString()}</div>
          </div>
          <button className="link" onClick={() => handleDelete(a.id)}>Delete</button>
        </section>
      ))}
    </div>
  );
}