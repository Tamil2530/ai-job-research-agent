from datetime import datetime
from pydantic import BaseModel, ConfigDict


class JobIn(BaseModel):
    title: str
    description: str


class AnalyzeRequest(BaseModel):
    skills: list[str]
    jobs: list[JobIn]


class JobResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_title: str
    required_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    match_percentage: float | None
    rank: int | None
    roadmap: str | None
    status: str
    error: str | None


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    user_skills: list[str]
    best_match_title: str | None
    jobs: list[JobResultOut]


class AnalysisSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    best_match_title: str | None