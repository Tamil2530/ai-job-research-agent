import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { analyze } from "../api";

export default function AnalyzePage() {
  const navigate = useNavigate();
  const [skills, setSkills] = useState([]);
  const [skillInput, setSkillInput] = useState("");
  const [jobs, setJobs] = useState([{ title: "", description: "" }]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function parseSkills(text) {
    return text
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
  }

  function mergeSkills(current, incoming) {
    const result = [...current];
    for (const s of incoming) {
      if (!result.some((x) => x.toLowerCase() === s.toLowerCase())) {
        result.push(s);
      }
    }
    return result;
  }

  function addSkill() {
    setSkills(mergeSkills(skills, parseSkills(skillInput)));
    setSkillInput("");
  }

  function updateJob(i, field, value) {
    setJobs(jobs.map((j, idx) => (idx === i ? { ...j, [field]: value } : j)));
  }

  async function handleSubmit() {
    setError("");

    // include anything still typed in the skill box
    const allSkills = mergeSkills(skills, parseSkills(skillInput));
    setSkills(allSkills);
    setSkillInput("");

    const validJobs = jobs.filter((j) => j.title.trim() && j.description.trim());
    if (allSkills.length === 0) return setError("Add at least one skill.");
    if (validJobs.length === 0)
      return setError("Add at least one job with a title and description.");

    setLoading(true);
    try {
      const data = await analyze(allSkills, validJobs);
      navigate(`/results/${data.id}`);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <section className="card">
        <h2>Your skills</h2>
        <div className="row">
          <input
            value={skillInput}
            placeholder="Type skills, e.g. Python, React, Git, then press Enter"
            onChange={(e) => setSkillInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && addSkill()}
          />
          <button onClick={addSkill}>Add</button>
        </div>
        <div className="tags">
          {skills.map((s) => (
            <span key={s} className="tag neutral">
              {s}
              <button
                className="x"
                onClick={() => setSkills(skills.filter((x) => x !== s))}
              >
                ×
              </button>
            </span>
          ))}
        </div>
      </section>

      {jobs.map((job, i) => (
        <section key={i} className="card">
          <div className="row between">
            <h2>Job {i + 1}</h2>
            {jobs.length > 1 && (
              <button
                className="link"
                onClick={() => setJobs(jobs.filter((_, idx) => idx !== i))}
              >
                Remove
              </button>
            )}
          </div>
          <input
            value={job.title}
            placeholder="Job title"
            onChange={(e) => updateJob(i, "title", e.target.value)}
          />
          <textarea
            rows={6}
            value={job.description}
            placeholder="Paste the job description here"
            onChange={(e) => updateJob(i, "description", e.target.value)}
          />
        </section>
      ))}

      <div className="row">
        <button
          className="secondary"
          onClick={() => setJobs([...jobs, { title: "", description: "" }])}
        >
          + Add another job
        </button>
        <button onClick={handleSubmit} disabled={loading}>
          {loading ? "Analyzing… this can take a minute" : "Analyze"}
        </button>
      </div>
      {error && <p className="error">{error}</p>}
    </div>
  );
}