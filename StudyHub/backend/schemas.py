from datetime import date
from typing import Literal
from pydantic import BaseModel, Field

#validate the information needed to create an assignment
class AssignmentCreate(BaseModel):
    #check the length of the title and module
    title: str = Field(min_length=1, max_length=200)
    module: str = Field(min_length=1, max_length=100)
    #the description is optional
    description: str = Field(default="", max_length=500)
    #check that the deadline is a valid date
    deadline: date
    #only allow these three priority levels
    priority: Literal["Low", "Medium", "High"]

#validate the information needed to update an assignment
class AssignmentUpdate(AssignmentCreate):
    #store whether the assignment is completed
    completed: bool

#validate the information needed to record a study session
class StudySessionCreate(BaseModel):
    #check the module name
    module: str = Field(min_length=1, max_length=100)
    #check the study date
    study_date: date
    #only allow durations greater than zero
    duration: int = Field(gt=0)