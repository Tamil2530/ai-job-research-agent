import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { getAnalysis, BASE } from "../api";
import JobCard from "../components/JobCard";

export default function ResultsPage() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getAnalysis(id).then(setData).catch((e) => setError(e.message));
  }, [id]);

  if (error) return <p className="error">{error}</p>;
  if (!data) return <p>Loading…</p>;

  return (
    <div>
      {data.best_match_title && (
        <section className="card highlight">
          <h2>Best match: {data.best_match_title}</h2>
        </section>
      )}

      {data.jobs.map((job) => (
        <JobCard key={job.id} job={job} />
      ))}

      <div className="row">
        <a href={`${BASE}/analyses/${id}/report`} download>
          <button className="secondary">Download report</button>
        </a>
        <Link to="/">← Analyze more jobs</Link>
      </div>
    </div>
  );
}