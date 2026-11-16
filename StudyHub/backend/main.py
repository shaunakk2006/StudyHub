# All sources will be included in the final report.
from datetime import date, timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Assignment, StudySession
from schemas import AssignmentCreate, AssignmentUpdate, StudySessionCreate
from fastapi.middleware.cors import CORSMiddleware


#Create the StudyHub application
app = FastAPI(title="StudyHub API")

#Allow the local frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"]
)

#Home 
@app.get("/")
def home():
    return {"message": "Welcome to StudyHub"}

#Open a database session for each request
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

#ASSIGNMENTS
#Add a new assignment
@app.post("/assignments", status_code=status.HTTP_201_CREATED)
def create_assignment(
    assignment: AssignmentCreate,
    db: Session = Depends(get_db)
):
    new_assignment = Assignment(
        title=assignment.title,
        module=assignment.module,
        description=assignment.description,
        deadline=assignment.deadline,
        priority=assignment.priority,
        completed=False
    )

    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)

    return {
        "id": new_assignment.id,
        "title": new_assignment.title,
        "module": new_assignment.module,
        "description": new_assignment.description,
        "deadline": str(new_assignment.deadline),
        "priority": new_assignment.priority,
        "completed": new_assignment.completed
    }

#Get all assignments from MySQL
@app.get("/assignments")
def get_assignments(db: Session = Depends(get_db)):

    assignments = db.query(Assignment).all()

    return assignments

#Get assignments due within the next 7 days
@app.get("/assignments/upcoming")
def get_upcoming_assignments(db: Session = Depends(get_db)):

    today = date.today()
    next_week = today + timedelta(days=7)

    upcoming = db.query(Assignment).filter(
        Assignment.deadline >= today,
        Assignment.deadline <= next_week,
        Assignment.completed.is_(False)
    ).order_by(Assignment.deadline).all()

    return upcoming

#Get overdue assignments
@app.get("/assignments/overdue")
def get_overdue_assignments(db: Session = Depends(get_db)):

    today = date.today()

    overdue = db.query(Assignment).filter(
        Assignment.deadline < today,
        Assignment.completed.is_(False)
    ).order_by(Assignment.deadline).all()

    return overdue

#Update an existing assignment
@app.put("/assignments/{assignment_id}")
def update_assignment(
    assignment_id: int,
    updated: AssignmentUpdate,
    db: Session = Depends(get_db)
):
    assignment = db.get(Assignment, assignment_id)

    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail="Assignment not found"
        )

    assignment.title = updated.title
    assignment.module = updated.module
    assignment.description = updated.description
    assignment.deadline = updated.deadline
    assignment.priority = updated.priority
    assignment.completed = updated.completed

    db.commit()
    db.refresh(assignment)

    return assignment

#Delete an assignment
@app.delete("/assignments/{assignment_id}")
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):
    assignment = db.get(Assignment, assignment_id)

    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail="Assignment not found"
        )

    db.delete(assignment)
    db.commit()

    return {"message": "Assignment deleted successfully"}


#STUDY SESSION 
#Record a new study session
@app.post("/study-sessions", status_code=201)
def create_study_session(
    session: StudySessionCreate,
    db: Session = Depends(get_db)
):
    new_session = StudySession(
        module=session.module,
        study_date=session.study_date,
        duration=session.duration
    )

    db.add(new_session)
    db.commit()
    db.refresh(new_session)

    return new_session

#Get all recorded study sessions
@app.get("/study-sessions")
def get_study_sessions(db: Session = Depends(get_db)):

    sessions = db.query(StudySession).all()

    return sessions

# STUDY STATISTICS
#Calculate total study time
@app.get("/study-statistics")
def get_study_statistics(db: Session = Depends(get_db)):

    #Retrieve all study sessions
    sessions = db.query(StudySession).all()

    #Count the number of sessions
    total_sessions = len(sessions)

    #Add up the duration of each session
    total_minutes = sum(
        session.duration for session in sessions
    )

    #Convert minutes into hours
    total_hours = round(total_minutes / 60, 2)

    return {
        "total_sessions": total_sessions,
        "total_minutes": total_minutes,
        "total_hours": total_hours
    }
