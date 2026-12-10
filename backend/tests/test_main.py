"""Tests sans ESP32 et sans accès à un réseau externe."""
import unittest
from fastapi.testclient import TestClient
from app.main import app


class ApiLabTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "service": "alarme-iot-lab"})

    def test_echo(self):
        payload = {"device_id": "esp32-lab", "sequence": 7, "message": "ping"}
        response = self.client.post("/api/v1/_lab/echo", json=payload)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIs(body["ack"], True)
        self.assertEqual(body["device_id"], payload["device_id"])
        self.assertEqual(body["sequence"], payload["sequence"])
        self.assertEqual(body["received_message"], "ping")
        self.assertIn("server_time_utc", body)

    def test_invalid_payload(self):
        response = self.client.post(
            "/api/v1/_lab/echo", json={"device_id": "esp32-lab", "sequence": -1, "message": "ping"}
        )
        self.assertEqual(response.status_code, 422)

    def test_reject_undeclared_data(self):
        response = self.client.post(
            "/api/v1/_lab/echo",
            json={"device_id": "esp32-lab", "sequence": 1, "message": "ping", "badge_uid": "SHOULD_NOT_SEND"},
        )
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
