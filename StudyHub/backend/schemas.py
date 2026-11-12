from datetime import date
from typing import Literal
from pydantic import BaseModel, Field

#Information needed to create an assignment
class AssignmentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    module: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    deadline: date
    priority: Literal["Low", "Medium", "High"]

#Information needed to update an assignment
class AssignmentUpdate(AssignmentCreate):
    completed: bool

#Information needed to record a study session
class StudySessionCreate(BaseModel):
    module: str = Field(min_length=1, max_length=100)
    study_date: date
    duration: int = Field(gt=0)
