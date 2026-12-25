from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class ProfileCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=100)

class ProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    role: str
    created_at: datetime

class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    extracted_text: str
    corrected_summary: Optional[str]

class ResumeCorrection(BaseModel):
    corrected_summary: str = Field(min_length=1, max_length=5000)

class InterviewCreate(BaseModel):
    profile_id: int
    resume_id: int
    mode: str = Field(pattern="^(text|video)$")

class InterviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    mode: str

class AnswerCreate(BaseModel):
    question_id: Optional[int] = None
    transcript: str = Field(default="", max_length=5000)
    skipped: bool = False

class QuestionOut(BaseModel):
    id: int
    text: str
    category: str
    sequence: int

class AnswerNextOut(BaseModel):
    question: Optional[QuestionOut] = None
    progress: dict

class ReportOut(BaseModel):
    interview_id: int
    category_scores: dict
    overall_score: float
    feedback: dict
    rubric_version: str
