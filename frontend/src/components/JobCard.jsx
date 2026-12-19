import ReactMarkdown from "react-markdown";

export default function JobCard({ job }) {
  if (job.status === "failed") {
    return (
      <section className="card failed">
        <h3>{job.job_title}</h3>
        <p className="error">Could not analyze this job: {job.error}</p>
      </section>
    );
  }

  return (
    <section className="card">
      <div className="row between">
        <h3>{job.rank ? `#${job.rank} ` : ""}{job.job_title}</h3>
        <strong>{job.match_percentage}%</strong>
      </div>

      <div className="bar"><div className="fill" style={{ width: `${job.match_percentage}%` }} /></div>

      <h4>Matched skills</h4>
      <div className="tags">
        {job.matched_skills.length === 0 && <span className="muted">None</span>}
        {job.matched_skills.map((s) => <span key={s} className="tag good">{s}</span>)}
      </div>

      <h4>Missing skills</h4>
      <div className="tags">
        {job.missing_skills.length === 0 && <span className="muted">None, you have everything!</span>}
        {job.missing_skills.map((s) => <span key={s} className="tag bad">{s}</span>)}
      </div>

      {job.roadmap && (
        <details>
          <summary>Learning roadmap</summary>
          <div className="markdown"><ReactMarkdown>{job.roadmap}</ReactMarkdown></div>
        </details>
      )}
    </section>
  );
}