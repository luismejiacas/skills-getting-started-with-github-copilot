"""Pytest configuration and shared fixtures for FastAPI tests."""

import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


# Store initial activities state for resetting between tests
INITIAL_ACTIVITIES = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Basketball Team": {
        "description": "Practice team skills and compete in interschool basketball games",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 6:00 PM",
        "max_participants": 15,
        "participants": ["tyler@mergington.edu", "nina@mergington.edu"]
    },
    "Swimming Club": {
        "description": "Swim training and water safety for all levels",
        "schedule": "Mondays and Wednesdays, 3:30 PM - 5:00 PM",
        "max_participants": 20,
        "participants": ["alex@mergington.edu", "hannah@mergington.edu"]
    },
    "Art Club": {
        "description": "Explore drawing, painting, and creative design projects",
        "schedule": "Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 18,
        "participants": ["isabella@mergington.edu", "liam@mergington.edu"]
    },
    "Drama Society": {
        "description": "Rehearse performances and develop stagecraft skills",
        "schedule": "Fridays, 4:00 PM - 6:00 PM",
        "max_participants": 20,
        "participants": ["sophia@mergington.edu", "mason@mergington.edu"]
    },
    "Debate Team": {
        "description": "Practice public speaking and competitive debating",
        "schedule": "Tuesdays, 5:00 PM - 6:30 PM",
        "max_participants": 16,
        "participants": ["olivia@mergington.edu", "ethan@mergington.edu"]
    },
    "Math Olympiad Club": {
        "description": "Solve challenging math problems and prepare for competitions",
        "schedule": "Thursdays, 4:30 PM - 6:00 PM",
        "max_participants": 15,
        "participants": ["sophia@mergington.edu", "james@mergington.edu"]
    }
}


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset the in-memory activities database to initial state before each test.
    
    This autouse fixture ensures test isolation by resetting the shared
    in-memory database state before each test runs, preventing state
    from one test affecting another.
    """
    # Reset activities to initial state before test runs
    activities.clear()
    activities.update(INITIAL_ACTIVITIES)
    yield
    # Optional: Clean up after test (not strictly necessary for this fixture)


@pytest.fixture
def client():
    """Fixture that provides a TestClient for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
def sample_email():
    """Fixture that provides a test email address for signup/unregister tests."""
    return "test_student@mergington.edu"


@pytest.fixture
def activity_name():
    """Fixture that provides a valid activity name for testing."""
    return "Chess Club"


@pytest.fixture
def nonexistent_activity():
    """Fixture that provides a non-existent activity name for testing error cases."""
    return "Non-Existent Activity"
