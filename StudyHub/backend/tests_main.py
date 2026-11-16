
import os

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from database import Base
from main import app, get_db
from models import Assignment, StudySession


# ==========================================
# TEST DATABASE SETUP
# ==========================================

# Load database settings
load_dotenv()

# Connect to the separate MySQL testing database
test_database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "3306")),
    database="studyhub_test_db"
)

# Create the testing database engine
test_engine = create_engine(
    test_database_url,
    pool_pre_ping=True
)

# Create testing database sessions
TestingSessionLocal = sessionmaker(bind=test_engine)


# Replace the normal database connection with the test database
def override_get_db():
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


# Prepare the test database before running tests
@pytest.fixture(scope="session", autouse=True)
def setup_test_database():

    # Safety check: never use the main database
    assert test_engine.url.database == "studyhub_test_db"

    # Create tables in the testing database
    Base.metadata.create_all(bind=test_engine)

    # Tell FastAPI to use the test database
    app.dependency_overrides[get_db] = override_get_db

    yield

    # Restore the normal database connection
    app.dependency_overrides.pop(get_db, None)

    test_engine.dispose()


# Clear test data before each test
@pytest.fixture(autouse=True)
def clear_test_data(setup_test_database):

    db = TestingSessionLocal()

    try:
        db.query(StudySession).delete()
        db.query(Assignment).delete()
        db.commit()
    finally:
        db.close()


# Create the FastAPI testing client
client = TestClient(app)


# ==========================================
# TEST 1 - HOME PAGE
# ==========================================

def test_home():

    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Welcome to StudyHub"
    }


# ==========================================
# TEST 2 - CREATE ASSIGNMENT
# ==========================================

def test_create_assignment():

    assignment = {
        "title": "Cloud Application Development CA",
        "module": "Cloud Application Development",
        "description": "Complete StudyHub project",
        "deadline": "2026-11-20",
        "priority": "High"
    }

    response = client.post(
        "/assignments",
        json=assignment
    )

    assert response.status_code == 201
    assert response.json()["title"] == assignment["title"]
    assert response.json()["priority"] == "High"


# ==========================================
# TEST 3 - VIEW ALL ASSIGNMENTS
# ==========================================

def test_get_assignments():

    response = client.get("/assignments")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ==========================================
# TEST 4 - UPDATE ASSIGNMENT
# ==========================================

def test_update_assignment():

    assignment = {
        "title": "Cloud CA",
        "module": "Cloud Application Development",
        "description": "Finish project",
        "deadline": "2026-11-20",
        "priority": "High"
    }

    # Create an assignment first
    create_response = client.post(
        "/assignments",
        json=assignment
    )

    assert create_response.status_code == 201

    assignment_id = create_response.json()["id"]

    # Updated assignment information
    updated_assignment = {
        "title": "Updated Cloud CA",
        "module": "Cloud Application Development",
        "description": "Finish report and video",
        "deadline": "2026-11-25",
        "priority": "Medium",
        "completed": True
    }

    response = client.put(
        f"/assignments/{assignment_id}",
        json=updated_assignment
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Cloud CA"
    assert response.json()["completed"] is True


# ==========================================
# TEST 5 - DELETE ASSIGNMENT
# ==========================================

def test_delete_assignment():

    assignment = {
        "title": "Test Assignment",
        "module": "Cloud Application Development",
        "description": "Assignment to delete",
        "deadline": "2026-11-20",
        "priority": "Low"
    }

    # Create an assignment first
    create_response = client.post(
        "/assignments",
        json=assignment
    )

    assert create_response.status_code == 201

    assignment_id = create_response.json()["id"]

    # Delete the assignment
    response = client.delete(
        f"/assignments/{assignment_id}"
    )

    assert response.status_code == 200

    assert response.json()["message"] == (
        "Assignment deleted successfully"
    )

    # Confirm the assignment was deleted
    get_response = client.get("/assignments")

    ids = [
        item["id"]
        for item in get_response.json()
    ]

    assert assignment_id not in ids


# ==========================================
# TEST 6 - VIEW STUDY SESSIONS
# ==========================================

def test_get_study_sessions():

    response = client.get("/study-sessions")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ==========================================
# TEST 7 - STUDY STATISTICS
# ==========================================

def test_study_statistics():

    response = client.get("/study-statistics")

    assert response.status_code == 200

    assert "total_sessions" in response.json()
    assert "total_minutes" in response.json()
    assert "total_hours" in response.json()


# ==========================================
# TEST 8 - UPCOMING ASSIGNMENTS
# ==========================================

def test_upcoming_deadlines():

    response = client.get("/assignments/upcoming")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# ==========================================
# TEST 9 - OVERDUE ASSIGNMENTS
# ==========================================

def test_overdue_assignments():

    response = client.get("/assignments/overdue")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
