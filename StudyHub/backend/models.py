from sqlalchemy import Column, Integer, String, Date, Boolean
from database import Base

#Table to store student assignments
class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    module = Column(String(100), nullable=False)
    description = Column(String(500))
    deadline = Column(Date, nullable=False)
    priority = Column(String(20), nullable=False)
    completed = Column(Boolean, default=False)

#Table to store study sessions
class StudySession(Base):
    __tablename__ = "study_sessions"

    id = Column(Integer, primary_key=True, index=True)
    module = Column(String(100), nullable=False)
    study_date = Column(Date, nullable=False)
    duration = Column(Integer, nullable=False)
