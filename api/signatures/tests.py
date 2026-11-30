import base64
import hashlib
import hmac
import json

from django.test import Client, SimpleTestCase


class SignatureApiTests(SimpleTestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        response = self.client.get("/api/csrf")
        self.csrf_token = response.json()["csrfToken"]

    def test_generates_signed_jwt_with_csrf(self):
        payload = {
            "apiKey": "api_123",
            "method": "POST",
            "endpoint": "/api/payment",
            "secret": "test-secret",
            "body": '{"amount":100}',
        }
        response = self.client.post(
            "/api/generate",
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=self.csrf_token,
            HTTP_ORIGIN="http://127.0.0.1:5174",
            HTTP_HOST="127.0.0.1:8005",
        )
        self.assertEqual(response.status_code, 200)
        encoded_header, encoded_payload, signature = response.json()["jwt"].split(".")
        decoded_payload = json.loads(
            base64.urlsafe_b64decode(encoded_payload + "=" * (-len(encoded_payload) % 4))
        )
        self.assertEqual(decoded_payload["apiKey"], payload["apiKey"])
        self.assertEqual(decoded_payload["method"], payload["method"])
        self.assertEqual(decoded_payload["endpoint"], payload["endpoint"])
        self.assertEqual(decoded_payload["body"], payload["body"])
        self.assertNotIn("secret", decoded_payload)
        expected = hmac.new(
            payload["secret"].encode(),
            f"{encoded_header}.{encoded_payload}".encode(),
            hashlib.sha256,
        ).digest()
        self.assertEqual(signature, base64.urlsafe_b64encode(expected).decode().rstrip("="))

    def test_rejects_missing_csrf_token(self):
        response = self.client.post("/api/generate", "{}", content_type="application/json")
        self.assertEqual(response.status_code, 403)

    def test_accepts_local_vue_origins_and_rejects_untrusted_origin(self):
        for origin, expected_status in (
            ("http://127.0.0.1:5174", 200),
            ("http://127.0.0.1:5175", 200),
            ("http://localhost:5175", 200),
            ("http://example.com:5175", 403),
        ):
            with self.subTest(origin=origin):
                response = self.client.post(
                    "/api/generate",
                    "{}",
                    content_type="application/json",
                    HTTP_X_CSRFTOKEN=self.csrf_token,
                    HTTP_ORIGIN=origin,
                    HTTP_HOST="127.0.0.1:8009",
                )
                self.assertEqual(response.status_code, expected_status)

    def test_rejects_invalid_json_and_non_object(self):
        for body in ("{", "[]"):
            with self.subTest(body=body):
                response = self.client.post(
                    "/api/generate",
                    body,
                    content_type="application/json",
                    HTTP_X_CSRFTOKEN=self.csrf_token,
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn("error", response.json())
