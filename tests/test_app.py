import unittest
from app import app


class BriefReadyApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "success")

    def test_rejects_invalid_json(self):
        response = self.client.post("/api/analyze", data="not-json", content_type="application/json")
        self.assertEqual(response.status_code, 400)

    def test_rejects_short_request(self):
        response = self.client.post("/api/analyze", json={"project_request": "too short"})
        self.assertEqual(response.status_code, 400)

    def test_analyzes_valid_request(self):
        response = self.client.post("/api/analyze", json={
            "project_request": "Build a website where customers can browse products and place orders."
        })
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["status"], "success")
        self.assertTrue(payload["analysis"]["checklist"])
        self.assertIn("questions", payload["analysis"])

    def test_rejects_non_string_request(self):
        response = self.client.post("/api/analyze", json={"project_request": ["not", "text"]})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
