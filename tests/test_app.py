import unittest
from copy import deepcopy

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.original_activities = deepcopy(activities)
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        activities.clear()
        activities.update(self.original_activities)

    def test_unregister_removes_only_target_signup_and_allows_signup_again(self):
        email = "michael@mergington.edu"
        activities["Programming Class"]["participants"].append(email)
        expected = deepcopy(activities)
        expected["Chess Club"]["participants"].remove(email)

        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": email}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["message"], f"Unregistered {email} from Chess Club"
        )
        self.assertEqual(self.client.get("/activities").json(), expected)
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": email}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"].count(email), 1)

    def test_unknown_activity_does_not_change_signups(self):
        response = self.client.delete(
            "/activities/Unknown/signup", params={"email": "michael@mergington.edu"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")
        self.assertEqual(activities, self.original_activities)

    def test_unregistered_participant_does_not_change_signups(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json()["detail"], "Student not signed up for this activity"
        )
        self.assertEqual(activities, self.original_activities)

    def test_email_is_required(self):
        response = self.client.delete("/activities/Chess%20Club/signup")
        self.assertEqual(response.status_code, 422)
        self.assertEqual(activities, self.original_activities)
