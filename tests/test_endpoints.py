"""Test cases for FastAPI endpoints using the AAA (Arrange-Act-Assert) pattern."""

import pytest


class TestRootEndpoint:
    """Tests for the GET / (root) endpoint."""

    def test_root_redirects_to_index_html(self, client):
        """
        Test that the root endpoint redirects to the static index.html page.

        Arrange: TestClient is ready (from fixture)
        Act: Make a GET request to /
        Assert: Response status is 307 (temporary redirect) and Location header points to /static/index.html
        """
        # Arrange
        # client fixture is already provided

        # Act
        response = client.get("/", follow_redirects=False)

        # Assert
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"


class TestGetActivitiesEndpoint:
    """Tests for the GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client):
        """
        Test that the /activities endpoint returns all available activities.

        Arrange: Expected activity count and structure
        Act: Make a GET request to /activities
        Assert: Response is 200, contains 9 activities, and each has required fields
        """
        # Arrange
        expected_activity_count = 9
        required_fields = {"description", "schedule", "max_participants", "participants"}

        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        assert response.status_code == 200
        assert isinstance(activities, dict)
        assert len(activities) == expected_activity_count
        
        # Verify each activity has required fields
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_name, str)
            assert isinstance(activity_data, dict)
            assert required_fields.issubset(set(activity_data.keys()))
            assert isinstance(activity_data["participants"], list)

    def test_get_activities_contains_expected_activities(self, client):
        """
        Test that specific expected activities are in the response.

        Arrange: List of expected activity names
        Act: Make a GET request to /activities
        Assert: Response contains all expected activities
        """
        # Arrange
        expected_activities = {
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Swimming Club",
            "Art Club",
            "Drama Society",
            "Debate Team",
            "Math Olympiad Club",
        }

        # Act
        response = client.get("/activities")
        activities = response.json()

        # Assert
        assert expected_activities == set(activities.keys())

    def test_get_activities_shows_initial_participants(self, client):
        """
        Test that activities show their initial participants.

        Arrange: Expected initial participants for Chess Club
        Act: Make a GET request to /activities and extract Chess Club data
        Assert: Chess Club contains expected initial participants
        """
        # Arrange
        expected_chess_participants = {"michael@mergington.edu", "daniel@mergington.edu"}

        # Act
        response = client.get("/activities")
        activities = response.json()
        chess_participants = set(activities["Chess Club"]["participants"])

        # Assert
        assert chess_participants == expected_chess_participants


class TestSignupForActivityEndpoint:
    """Tests for the POST /activities/{activity_name}/signup endpoint."""

    def test_signup_for_activity_success(self, client, activity_name, sample_email):
        """
        Test successful signup for an activity.

        Arrange: Valid activity name and unique student email
        Act: Make a POST request to sign up
        Assert: Response is 200, contains success message, and student appears in participants
        """
        # Arrange
        # activity_name = "Chess Club", sample_email provided by fixtures

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={sample_email}"
        )

        # Assert
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]
        assert sample_email in response.json()["message"]

        # Verify participant was added by checking activities
        check_response = client.get("/activities")
        activities = check_response.json()
        assert sample_email in activities[activity_name]["participants"]

    def test_signup_for_nonexistent_activity_returns_404(
        self, client, nonexistent_activity, sample_email
    ):
        """
        Test signup for a non-existent activity returns 404.

        Arrange: Non-existent activity name and student email
        Act: Make a POST request with invalid activity name
        Assert: Response is 404 with "Activity not found" detail
        """
        # Arrange
        # nonexistent_activity and sample_email provided by fixtures

        # Act
        response = client.post(
            f"/activities/{nonexistent_activity}/signup?email={sample_email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_signup_already_signed_up_returns_400(self, client, activity_name):
        """
        Test that signing up an already-registered student returns 400.

        Arrange: Valid activity and an email already in participants list
        Act: Make a POST request to sign up with duplicate email
        Assert: Response is 400 with "Student already signed up" detail
        """
        # Arrange
        already_signed_email = "michael@mergington.edu"  # Already in Chess Club

        # Act
        response = client.post(
            f"/activities/{activity_name}/signup?email={already_signed_email}"
        )

        # Assert
        assert response.status_code == 400
        assert "Student already signed up" in response.json()["detail"]

    def test_signup_multiple_students_to_same_activity(self, client, activity_name):
        """
        Test that multiple different students can sign up for the same activity.

        Arrange: Valid activity name and two different student emails
        Act: Sign up two different students sequentially
        Assert: Both signups succeed and both students appear in participants
        """
        # Arrange
        student1_email = "new_student1@mergington.edu"
        student2_email = "new_student2@mergington.edu"

        # Act
        response1 = client.post(
            f"/activities/{activity_name}/signup?email={student1_email}"
        )
        response2 = client.post(
            f"/activities/{activity_name}/signup?email={student2_email}"
        )

        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 200

        # Verify both students are in the activity
        check_response = client.get("/activities")
        activities = check_response.json()
        participants = activities[activity_name]["participants"]
        assert student1_email in participants
        assert student2_email in participants


class TestUnregisterFromActivityEndpoint:
    """Tests for the DELETE /activities/{activity_name}/signup endpoint."""

    def test_unregister_from_activity_success(self, client, activity_name):
        """
        Test successful unregistration from an activity.

        Arrange: Valid activity and email of a current participant
        Act: Make a DELETE request to unregister
        Assert: Response is 200, contains success message, student removed from participants
        """
        # Arrange
        participant_email = "michael@mergington.edu"  # Already in Chess Club

        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup?email={participant_email}"
        )

        # Assert
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]
        assert participant_email in response.json()["message"]

        # Verify participant was removed
        check_response = client.get("/activities")
        activities = check_response.json()
        assert participant_email not in activities[activity_name]["participants"]

    def test_unregister_from_nonexistent_activity_returns_404(
        self, client, nonexistent_activity, sample_email
    ):
        """
        Test unregistering from a non-existent activity returns 404.

        Arrange: Non-existent activity name and student email
        Act: Make a DELETE request with invalid activity name
        Assert: Response is 404 with "Activity not found" detail
        """
        # Arrange
        # nonexistent_activity and sample_email provided by fixtures

        # Act
        response = client.delete(
            f"/activities/{nonexistent_activity}/signup?email={sample_email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]

    def test_unregister_not_signed_up_returns_404(self, client, activity_name):
        """
        Test that unregistering a student not in the activity returns 404.

        Arrange: Valid activity and email of a student not in participants
        Act: Make a DELETE request with non-participant email
        Assert: Response is 404 with "Student is not signed up" detail
        """
        # Arrange
        not_signed_email = "not_a_participant@mergington.edu"

        # Act
        response = client.delete(
            f"/activities/{activity_name}/signup?email={not_signed_email}"
        )

        # Assert
        assert response.status_code == 404
        assert "Student is not signed up" in response.json()["detail"]

    def test_unregister_multiple_times_fails_second_time(self, client, activity_name):
        """
        Test that unregistering twice returns 404 on second attempt.

        Arrange: Valid activity and a participant email
        Act: Make first DELETE request (succeeds), then second DELETE with same email
        Assert: First response is 200, second response is 404
        """
        # Arrange
        participant_email = "daniel@mergington.edu"  # Also in Chess Club

        # Act
        response1 = client.delete(
            f"/activities/{activity_name}/signup?email={participant_email}"
        )
        response2 = client.delete(
            f"/activities/{activity_name}/signup?email={participant_email}"
        )

        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 404
        assert "Student is not signed up" in response2.json()["detail"]


class TestSignupAndUnregisterFlow:
    """Integration tests for signup and unregister workflows."""

    def test_signup_then_unregister_flow(self, client, activity_name):
        """
        Test the complete workflow of signing up and then unregistering.

        Arrange: Valid activity, student email, and initial state
        Act: (1) Sign up the student, (2) Verify in participants, (3) Unregister, (4) Verify removed
        Assert: All operations succeed and state changes are reflected
        """
        # Arrange
        integration_test_email = "integration_test@mergington.edu"

        # Act - Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup?email={integration_test_email}"
        )

        # Assert signup succeeded
        assert signup_response.status_code == 200

        # Act - Verify student is in participants
        check_response1 = client.get("/activities")
        assert integration_test_email in check_response1.json()[activity_name]["participants"]

        # Act - Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/signup?email={integration_test_email}"
        )

        # Assert unregister succeeded
        assert unregister_response.status_code == 200

        # Act - Verify student is no longer in participants
        check_response2 = client.get("/activities")
        assert integration_test_email not in check_response2.json()[activity_name]["participants"]
