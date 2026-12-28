"""
Unit tests for the Mergington High School Activities API using AAA pattern.

Each test follows Arrange-Act-Assert structure:
- Arrange: Set up test data and fixtures
- Act: Call the endpoint being tested
- Assert: Verify the response and state
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def activities_data():
    """Fixture providing fresh activities data for each test."""
    return {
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
        }
    }


@pytest.fixture
def client(activities_data):
    """Fixture providing a TestClient with fresh activities for each test."""
    # Arrange: Replace app's activities with fresh test data
    app.state.activities = activities_data
    return TestClient(app)


class TestRootEndpoint:
    """Tests for GET / endpoint."""

    def test_root_redirects_to_static_index(self, client):
        """
        Arrange: Ready to make request
        Act: GET /
        Assert: Redirect response to /static/index.html
        """
        # Act
        response = client.get("/", follow_redirects=False)

        # Assert
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"


class TestGetActivitiesEndpoint:
    """Tests for GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """
        Arrange: Client with activities data
        Act: GET /activities
        Assert: Returns all activities with correct structure
        """
        # Act
        response = client.get("/activities")

        # Assert
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) == 3
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities

    def test_get_activities_returns_correct_structure(self, client):
        """
        Arrange: Client with activities data
        Act: GET /activities
        Assert: Each activity has required fields
        """
        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        chess_club = activities["Chess Club"]
        assert "description" in chess_club
        assert "schedule" in chess_club
        assert "max_participants" in chess_club
        assert "participants" in chess_club
        assert isinstance(chess_club["participants"], list)

    def test_get_activities_returns_correct_participant_count(self, client):
        """
        Arrange: Client with activities data
        Act: GET /activities
        Assert: Participant counts are accurate
        """
        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        assert len(activities["Chess Club"]["participants"]) == 2
        assert len(activities["Programming Class"]["participants"]) == 2
        assert len(activities["Gym Class"]["participants"]) == 2


class TestSignupEndpoint:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_signup_adds_participant_to_activity(self, client):
        """
        Arrange: Client with activities data, new email
        Act: POST /activities/Chess Club/signup with new email
        Assert: Participant is added to activity
        """
        # Arrange
        new_email = "alex@mergington.edu"

        # Act
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": new_email}
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert new_email in result["message"]

    def test_signup_updates_participants_list(self, client):
        """
        Arrange: Client with activities data, new email
        Act: POST /activities/Chess Club/signup with new email
        Assert: Participants list is updated in memory
        """
        # Arrange
        new_email = "alex@mergington.edu"

        # Act
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": new_email}
        )

        # Assert
        assert response.status_code == 200
        # Verify by fetching activities
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert new_email in activities["Chess Club"]["participants"]
        assert len(activities["Chess Club"]["participants"]) == 3

    def test_signup_to_different_activities(self, client):
        """
        Arrange: Client with activities data, new email
        Act: POST /activities/Programming Class/signup with new email
        Assert: Participant is added to correct activity
        """
        # Arrange
        new_email = "alex@mergington.edu"

        # Act
        response = client.post(
            "/activities/Programming Class/signup",
            params={"email": new_email}
        )

        # Assert
        assert response.status_code == 200
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert new_email in activities["Programming Class"]["participants"]
        assert new_email not in activities["Chess Club"]["participants"]


class TestUnregisterEndpoint:
    """Tests for POST /activities/{activity_name}/unregister endpoint."""

    def test_unregister_removes_participant_from_activity(self, client):
        """
        Arrange: Client with activities data, existing participant
        Act: POST /activities/Chess Club/unregister with existing participant
        Assert: Participant is removed from activity
        """
        # Arrange
        email_to_remove = "michael@mergington.edu"

        # Act
        response = client.post(
            "/activities/Chess Club/unregister",
            params={"email": email_to_remove}
        )

        # Assert
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert email_to_remove in result["message"]

    def test_unregister_updates_participants_list(self, client):
        """
        Arrange: Client with activities data, existing participant
        Act: POST /activities/Chess Club/unregister with existing participant
        Assert: Participant count decreases
        """
        # Arrange
        email_to_remove = "michael@mergington.edu"

        # Act
        response = client.post(
            "/activities/Chess Club/unregister",
            params={"email": email_to_remove}
        )

        # Assert
        assert response.status_code == 200
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email_to_remove not in activities["Chess Club"]["participants"]
        assert len(activities["Chess Club"]["participants"]) == 1

    def test_unregister_from_different_activities(self, client):
        """
        Arrange: Client with activities data
        Act: POST /activities/Programming Class/unregister with participant
        Assert: Only correct activity is affected
        """
        # Arrange
        email_to_remove = "emma@mergington.edu"

        # Act
        response = client.post(
            "/activities/Programming Class/unregister",
            params={"email": email_to_remove}
        )

        # Assert
        assert response.status_code == 200
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email_to_remove not in activities["Programming Class"]["participants"]
        # Chess Club should be unaffected
        assert len(activities["Chess Club"]["participants"]) == 2
