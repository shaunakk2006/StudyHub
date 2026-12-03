import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Base, engine
from main import app, get_db
from models import Assignment, StudySession

#use the existing database settings but change the database name
test_engine = create_engine(
    engine.url.set(database="studyhub_test_db")
)

#create a testing database session
TestSession = sessionmaker(bind=test_engine)
#create the testing client
client = TestClient(app)

#connect to the testing database
def get_test_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


#prepare the database before each test
@pytest.fixture(autouse=True)
def setup():
    #make sure the testing database is being used
    assert test_engine.url.database == "studyhub_test_db"

    #create the database tables
    Base.metadata.create_all(test_engine)

    #connect to the testing database
    db = TestSession()

    #clear previous testing information
    try:
        db.query(Assignment).delete()
        db.query(StudySession).delete()
        db.commit()
    finally:
        db.close()

    #tell fastapi to use the testing database
    app.dependency_overrides[get_db] = get_test_db
    #run the test
    yield
    #restore the original database connection
    app.dependency_overrides.clear()

#create sample assignment information
def sample_assignment():
    return {
        "title": "Test Assignment",
        "module": "Cloud",
        "description": "Test description",
        "deadline": str(date.today()),
        "priority": "High"
    }

#create an assignment for testing
def create_assignment():
    response = client.post(
        "/assignments",
        json=sample_assignment()
    )
    assert response.status_code == 201
    return response.json()

#create a study session for testing
def create_session():
    response = client.post(
        "/study-sessions",
        json={
            "module": "Cloud",
            "study_date": str(date.today()),
            "duration": 120
        }
    )

    assert response.status_code == 201
    return response.json()

#test 1 - check the home page
def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == ("Welcome to StudyHub")

#test 2 - create an assignment
def test_create_assignment():
    assignment = create_assignment()
    assert assignment["title"] == "Test Assignment"
    assert assignment["priority"] == "High"

#test 3 - get all assignments
def test_get_assignments():
    #create an assignment
    create_assignment()
    #get all assignments
    response = client.get("/assignments")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test Assignment"

#test 4 - update an assignment
def test_update_assignment():
    #create an assignment
    assignment = create_assignment()

    #get the assignment id
    assignment_id = assignment["id"]

    #change the assignment information
    assignment["title"] = "Updated Assignment"
    assignment["completed"] = True

    #update the assignment
    response = client.put(
        "/assignments/" + str(assignment_id),
        json=assignment
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Assignment"
    assert response.json()["completed"] == True

#test 5 - delete an assignment
def test_delete_assignment():
    #create an assignment
    assignment = create_assignment()

    #get the assignment id
    assignment_id = assignment["id"]

    #delete the assignment
    response = client.delete(
        "/assignments/" + str(assignment_id)
    )

    assert response.status_code == 200
    assert response.json()["message"] == ("Assignment deleted successfully")

    #check that the assignment was removed
    response = client.get("/assignments")
    assert response.status_code == 200
    assert len(response.json()) == 0

#test 6 - get study sessions
def test_get_study_sessions():
    #create a study session
    create_session()

    #get all study sessions
    response = client.get("/study-sessions")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["duration"] == 120


#test 7 - check the study statistics
def test_study_statistics():
    #create a two hour study session
    create_session()

    #get the study statistics
    response = client.get("/study-statistics")
    assert response.status_code == 200
    assert response.json()["total_sessions"] == 1
    assert response.json()["total_minutes"] == 120
    assert response.json()["total_hours"] == 2

#test 8 - check upcoming assignments
def test_upcoming_deadlines():
    #get sample assignment information
    assignment = sample_assignment()

    #set the deadline to three days from today
    assignment["deadline"] = str(date.today() + timedelta(days=3))

    #create the assignment
    created = client.post("/assignments", json=assignment)
    assert created.status_code == 201

    #get upcoming assignments
    response = client.get("/assignments/upcoming")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created.json()["id"]


#test 9 - check overdue assignments
def test_overdue_assignments():
    #get sample assignment information
    assignment = sample_assignment()

    #set the deadline to three days before today
    assignment["deadline"] = str(date.today() - timedelta(days=3))

    #create the assignment
    created = client.post("/assignments", json=assignment)
    assert created.status_code == 201

    #get overdue assignments
    response = client.get("/assignments/overdue")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created.json()["id"]


#test 10 - create a study session
def test_create_study_session():
    session = create_session()
    assert session["module"] == "Cloud"
    assert session["duration"] == 120

#test 11 - reject an empty assignment title
def test_empty_title():
    assignment = sample_assignment()
    assignment["title"] = ""
    response = client.post("/assignments", json=assignment)
    assert response.status_code == 422

#test 12 - reject an empty module name
def test_empty_module():
    assignment = sample_assignment()
    assignment["module"] = ""
    response = client.post("/assignments", json=assignment)
    assert response.status_code == 422


#test 13 - reject an invalid assignment priority
def test_invalid_priority():
    assignment = sample_assignment()
    assignment["priority"] = "Invalid"
    response = client.post("/assignments", json=assignment)
    assert response.status_code == 422


#test 14 - reject an invalid assignment deadline
def test_invalid_deadline():
    assignment = sample_assignment()
    assignment["deadline"] = "invalid date"
    response = client.post("/assignments", json=assignment)
    assert response.status_code == 422


#test 15 - reject a negative study duration
def test_invalid_duration():
    response = client.post("/study-sessions", json={
        "module": "Cloud",
        "study_date": str(date.today()),
        "duration": -60
    })
    assert response.status_code == 422


#test 16 - reject a study duration of zero
def test_zero_duration():
    response = client.post("/study-sessions", json={
        "module": "Cloud",
        "study_date": str(date.today()),
        "duration": 0
    })

    assert response.status_code == 422


#test 17 - update an assignment that does not exist
def test_update_missing_assignment():
    assignment = sample_assignment()
    assignment["completed"] = False

    response = client.put("/assignments/999999", json=assignment)
    assert response.status_code == 404
    assert response.json()["detail"] == ("Assignment not found")


#test 18 - delete an assignment that does not exist
def test_delete_missing_assignment():
    response = client.delete("/assignments/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == ("Assignment not found")

    #check overdue assignments
    response = client.get("/assignments/overdue")

    assert response.status_code == 200
    assert len(response.json()) == 0