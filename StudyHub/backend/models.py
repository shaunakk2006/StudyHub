from sqlalchemy import Column, Integer, String, Date, Boolean
from database import Base

#create the assignments table
class Assignment(Base):
    __tablename__ = "assignments"

    #unique id for each assignment
    id = Column(Integer, primary_key=True, index=True)

    #assignment information
    title = Column(String(200), nullable=False)
    module = Column(String(100), nullable=False)
    description = Column(String(500))
    deadline = Column(Date, nullable=False)
    priority = Column(String(20), nullable=False)

    #new assignments are unfinished by default
    completed = Column(Boolean, default=False)


#create the study sessions table
class StudySession(Base):
    __tablename__ = "study_sessions"

    #unique id for each study session
    id = Column(Integer, primary_key=True, index=True)

    #study session information
    module = Column(String(100), nullable=False)
    study_date = Column(Date, nullable=False)

    #store the study duration in minutes
    duration = Column(Integer, nullable=False)