from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to StudyHub"
    }

#Test adding a new assignment
def test_create_assignment():
    assignment = {
        "title": "Cloud Application Development CA",
        "module": "Cloud Application Development",
        "description": "Complete StudyHub project",
        "deadline": "2026-11-20",
        "priority": "High"
    }

    response = client.post("/assignments", json=assignment)

    assert response.status_code == 201
    assert response.json()["title"] == assignment["title"]
    assert response.json()["priority"] == "High"

#Test viewing all assignments
def test_get_assignments():
    response = client.get("/assignments")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

#Test editing an existing assignment
def test_update_assignment():
    assignment = {
        "title": "Cloud CA",
        "module": "Cloud Application Development",
        "description": "Finish project",
        "deadline": "2026-11-20",
        "priority": "High"
    }

    #Create an assignment first
    create_response = client.post("/assignments", json=assignment)
    assert create_response.status_code == 201

    assignment_id = create_response.json()["id"]

    #Update the assignment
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

#Test deleting an assignment
def test_delete_assignment():
    #Create an assignment first
    assignment = {
        "title": "Test Assignment",
        "module": "Cloud Application Development",
        "description": "Assignment to delete",
        "deadline": "2026-11-20",
        "priority": "Low"
    }

    create_response = client.post("/assignments", json=assignment)
    assert create_response.status_code == 201

    assignment_id = create_response.json()["id"]
    #Delete the assignment
    response = client.delete(f"/assignments/{assignment_id}")

    assert response.status_code == 200
    assert response.json()["message"] == "Assignment deleted successfully"

    #Check that the assignment no longer exists
    get_response = client.get("/assignments")
    ids = [item["id"] for item in get_response.json()]

    assert assignment_id not in ids


#Test viewing all study sessions
def test_get_study_sessions():
    response = client.get("/study-sessions")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


#Test calculating total study time
def test_study_statistics():
    response = client.get("/study-statistics")

    assert response.status_code == 200
    assert "total_sessions" in response.json()
    assert "total_minutes" in response.json()
    assert "total_hours" in response.json()

#Test viewing upcoming assignment deadlines
def test_upcoming_deadlines():
    response = client.get("/assignments/upcoming")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


#Test viewing overdue assignments
def test_overdue_assignments():
    response = client.get("/assignments/overdue")

    assert response.status_code == 200
    assert isinstance(response.json(), list)
