import unittest
from unittest.mock import patch

from app import app


class FlaskAppTests(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("version", response.get_json())

    def test_version(self):
        response = self.client.get("/version")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["version"], "v2")

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_health_failure(self):
        with patch.dict("os.environ", {"FAIL_HEALTH": "true"}):
            response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()