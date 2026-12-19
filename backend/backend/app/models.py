from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, JSON, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_skills = Column(JSON, default=list)
    best_match_title = Column(String, nullable=True)

    jobs = relationship("JobResult", back_populates="analysis", cascade="all, delete-orphan")


class JobResult(Base):
    __tablename__ = "job_results"

    id = Column(Integer, primary_key=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    job_title = Column(String)
    description = Column(Text)
    required_skills = Column(JSON, default=list)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    match_percentage = Column(Float, nullable=True)
    rank = Column(Integer, nullable=True)
    roadmap = Column(Text, nullable=True)
    status = Column(String, default="success")
    error = Column(String, nullable=True)

    analysis = relationship("Analysis", back_populates="jobs")