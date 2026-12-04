from typing import List, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    skills: List[str] = Field(..., min_length=1, max_length=30)


class SkillGapResponse(BaseModel):
    readiness_percent: float
    have: List[str]
    missing: List[str]


class InternshipItem(BaseModel):
    title: str
    company: Optional[str] = None
    location: Optional[str] = None
    url: Optional[str] = None
    match_score: float


class AnalyzeResponse(BaseModel):
    category: str
    skill_gap: Optional[SkillGapResponse] = None
    internships: List[InternshipItem]
