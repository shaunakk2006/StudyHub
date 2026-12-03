from datetime import date, timedelta
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Assignment, StudySession
from schemas import AssignmentCreate, AssignmentUpdate, StudySessionCreate

#create the fastapi application
app = FastAPI(title="StudyHub API")

#allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://studyhub-frontend-3rpi.onrender.com"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"]
)


#connect to the database
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


#display a welcome message
@app.get("/")
def home():
    return {"message": ("Welcome to StudyHub")}


#create a new assignment
@app.post("/assignments", status_code=201)
def create_assignment(
    assignment: AssignmentCreate,
    db: Session = Depends(get_db)
):

    #create an assignment using the information provided
    new_assignment = Assignment(
        title=assignment.title,
        module=assignment.module,
        description=assignment.description,
        deadline=assignment.deadline,
        priority=assignment.priority,
        completed=False
    )

    #add the assignment to the database
    db.add(new_assignment)

    #save the changes
    db.commit()

    #retrieve the saved assignment
    db.refresh(new_assignment)

    return new_assignment


#retrieve all assignments
@app.get("/assignments")
def get_assignments(db: Session = Depends(get_db)):

    #retrieve the assignments from the database
    assignments = db.query(Assignment).all()

    return assignments


#retrieve upcoming assignments
@app.get("/assignments/upcoming")
def get_upcoming_assignments(db: Session = Depends(get_db)):

    #get todays date
    today = date.today()

    #calculate the date seven days from today
    next_week = today + timedelta(days=7)

    #retrieve unfinished assignments due within seven days
    assignments = db.query(Assignment).filter(
        Assignment.deadline >= today,
        Assignment.deadline <= next_week,
        Assignment.completed.is_(False)
    ).order_by(Assignment.deadline).all()

    return assignments


#retrieve overdue assignments
@app.get("/assignments/overdue")
def get_overdue_assignments(db: Session = Depends(get_db)):

    #get todays date
    today = date.today()

    #retrieve unfinished assignments past their deadline
    assignments = db.query(Assignment).filter(
        Assignment.deadline < today,
        Assignment.completed.is_(False)
    ).order_by(Assignment.deadline).all()

    return assignments


#update an existing assignment
@app.put("/assignments/{assignment_id}")
def update_assignment(
    assignment_id: int,
    assignment: AssignmentUpdate,
    db: Session = Depends(get_db)
):

    #find the assignment using its id
    existing_assignment = db.get(Assignment, assignment_id)

    #display an error if the assignment does not exist
    if existing_assignment is None:
        raise HTTPException(
            status_code=404,
            detail=("Assignment not found")
        )

    #update the assignment information
    existing_assignment.title = assignment.title
    existing_assignment.module = assignment.module
    existing_assignment.description = assignment.description
    existing_assignment.deadline = assignment.deadline
    existing_assignment.priority = assignment.priority
    existing_assignment.completed = assignment.completed

    #save the changes
    db.commit()

    #retrieve the updated assignment
    db.refresh(existing_assignment)

    return existing_assignment


#delete an assignment
@app.delete("/assignments/{assignment_id}")
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db)
):

    #find the assignment using its id
    assignment = db.get(Assignment, assignment_id)

    #display an error if the assignment does not exist
    if assignment is None:
        raise HTTPException(
            status_code=404,
            detail=("Assignment not found")
        )

    #delete the assignment
    db.delete(assignment)

    #save the changes
    db.commit()

    #display a confirmation message
    return {"message": ("Assignment deleted successfully")}


#create a study session
@app.post("/study-sessions", status_code=201)
def create_study_session(
    session: StudySessionCreate,
    db: Session = Depends(get_db)
):

    #create a study session using the information provided
    new_session = StudySession(
        module=session.module,
        study_date=session.study_date,
        duration=session.duration
    )

    #add the study session to the database
    db.add(new_session)

    #save the changes
    db.commit()

    #retrieve the saved study session
    db.refresh(new_session)

    return new_session


#retrieve all study sessions
@app.get("/study-sessions")
def get_study_sessions(db: Session = Depends(get_db)):

    #retrieve the study sessions from the database
    sessions = db.query(StudySession).all()

    return sessions


#calculate the study statistics
@app.get("/study-statistics")
def get_study_statistics(db: Session = Depends(get_db)):

    #retrieve all study sessions
    sessions = db.query(StudySession).all()

    #count the number of study sessions
    total_sessions = len(sessions)

    #store the total study minutes
    total_minutes = 0

    #add the duration of each study session
    for session in sessions:
        total_minutes = total_minutes + session.duration

    #convert the total minutes into hours
    total_hours = round(total_minutes / 60, 2)

    #return the study statistics
    return {
        "total_sessions": total_sessions,
        "total_minutes": total_minutes,
        "total_hours": total_hours
    }