from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from google.genai import errors

from ..database import get_db
from ..models import Analysis, JobResult
from ..schemas import AnalyzeRequest, AnalysisOut, AnalysisSummary
from ..services.gemini_service import extract_skills, generate_roadmap
from ..services.skill_service import (
    find_matching_skill, find_missing_skill, cal_skill_match,
)

router = APIRouter(prefix="/api", tags=["analysis"])


def to_out(analysis: Analysis) -> AnalysisOut:
    out = AnalysisOut.model_validate(analysis)
    out.jobs.sort(key=lambda j: (j.rank is None, j.rank or 0))
    return out


def analyze_one(job, user_skills):
    try:
        req = extract_skills(job.title, job.description)
        matched = find_matching_skill(req, user_skills)
        missing = find_missing_skill(req, user_skills)
        pct = cal_skill_match(req, user_skills)
        if missing:
            roadmap = generate_roadmap(job.title, missing)
        else:
            roadmap = "Congratulations! You have all required skills."
        return {
            "status": "success",
            "required": req,
            "matched": matched,
            "missing": missing,
            "pct": pct,
            "roadmap": roadmap,
        }
    except (errors.APIError, ValueError) as e:
        return {"status": "failed", "error": f"Analysis failed: {e}"}


@router.post("/analyze", response_model=AnalysisOut)
def analyze(data: AnalyzeRequest, db: Session = Depends(get_db)):
    analysis = Analysis(user_skills=data.skills)

    with ThreadPoolExecutor(max_workers=3) as pool:
        outcomes = list(pool.map(lambda j: analyze_one(j, data.skills), data.jobs))

    for job, out in zip(data.jobs, outcomes):
        row = JobResult(
            job_title=job.title,
            description=job.description,
            status=out["status"],
        )
        if out["status"] == "success":
            row.required_skills = out["required"]
            row.matched_skills = out["matched"]
            row.missing_skills = out["missing"]
            row.match_percentage = out["pct"]
            row.roadmap = out["roadmap"]
        else:
            row.error = out["error"]
        analysis.jobs.append(row)

    ok = sorted(
        [j for j in analysis.jobs if j.status == "success"],
        key=lambda j: j.match_percentage,
        reverse=True,
    )
    for i, j in enumerate(ok, start=1):
        j.rank = i
    analysis.best_match_title = ok[0].job_title if ok else None

    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return to_out(analysis)


@router.get("/analyses", response_model=list[AnalysisSummary])
def list_analyses(db: Session = Depends(get_db)):
    return db.query(Analysis).order_by(Analysis.created_at.desc()).all()


@router.get("/analyses/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return to_out(analysis)


@router.get("/analyses/{analysis_id}/report")
def download_report(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    out = to_out(analysis)
    lines = ["------- AI JOB MATCH REPORT -------", ""]
    for j in out.jobs:
        lines.append(f"Rank: {j.rank if j.rank else '-'}")
        lines.append(f"Job: {j.job_title}")
        if j.status == "success":
            lines.append(f"Match: {j.match_percentage}%")
            lines.append(f"Matched skills: {', '.join(j.matched_skills)}")
            lines.append(f"Missing skills: {', '.join(j.missing_skills)}")
        else:
            lines.append(f"Failed: {j.error}")
        lines.append("----------------------------")

    return PlainTextResponse(
        "\n".join(lines),
        headers={
            "Content-Disposition": f'attachment; filename="job_report_{analysis_id}.txt"'
        },
    )


@router.delete("/analyses/{analysis_id}")
def delete_analysis(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.get(Analysis, analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    db.delete(analysis)
    db.commit()
    return {"deleted": analysis_id}