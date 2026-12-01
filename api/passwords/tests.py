import io
import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.error import URLError

from django.test import Client, SimpleTestCase

from .rate_limit import seconds_until_allowed


class PasswordRangeTests(SimpleTestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)
        self.csrf_token = self.client.get("/api/csrf").json()["csrfToken"]
        limiter = patch("passwords.views.seconds_until_allowed", return_value=0)
        self.rate_limit = limiter.start()
        self.addCleanup(limiter.stop)

    def post_range(self, data, **headers):
        return self.client.post(
            "/api/password-range",
            data=data if isinstance(data, str) else json.dumps(data),
            content_type="application/json",
            **headers,
        )

    @patch("passwords.views.urlopen")
    def test_sends_only_prefix_to_fixed_upstream_with_padding(self, urlopen):
        urlopen.return_value = io.BytesIO(b"0123456789ABCDEF0123456789ABCDEF012:3\r\n")
        response = self.post_range({"prefix": "a1b2c"}, HTTP_X_CSRFTOKEN=self.csrf_token)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["hashes"], "0123456789ABCDEF0123456789ABCDEF012:3\r\n")
        self.assertIn("no-store", response.headers["Cache-Control"])
        upstream = urlopen.call_args.args[0]
        self.assertEqual(upstream.full_url, "https://api.pwnedpasswords.com/range/A1B2C")
        self.assertEqual(upstream.get_header("Add-padding"), "true")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 8)

    @patch("passwords.views.urlopen")
    def test_rejects_bad_prefix_and_extra_fields_without_upstream_call(self, urlopen):
        for data in (
            "{",
            [],
            {},
            {"prefix": "1234"},
            {"prefix": "1234/"},
            {"prefix": 12345},
            {"prefix": "ABCDE", "password": "do-not-send"},
        ):
            with self.subTest(data=data):
                response = self.post_range(data, HTTP_X_CSRFTOKEN=self.csrf_token)
                self.assertEqual(response.status_code, 400)
                self.assertIn("no-store", response.headers["Cache-Control"])
        urlopen.assert_not_called()
        self.rate_limit.assert_not_called()

    @patch("passwords.views.urlopen")
    def test_requires_csrf(self, urlopen):
        response = self.post_range({"prefix": "ABCDE"})
        self.assertEqual(response.status_code, 403)
        urlopen.assert_not_called()

    @patch("passwords.views.urlopen")
    def test_limit_returns_429_without_calling_upstream(self, urlopen):
        self.rate_limit.return_value = 1
        response = self.post_range({"prefix": "ABCDE"}, HTTP_X_CSRFTOKEN=self.csrf_token)
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.headers["Retry-After"], "1")
        self.assertIn("no-store", response.headers["Cache-Control"])
        urlopen.assert_not_called()

    @patch("passwords.views.urlopen")
    def test_storage_failure_is_reported_without_calling_upstream(self, urlopen):
        self.rate_limit.side_effect = sqlite3.OperationalError("unavailable")
        response = self.post_range({"prefix": "ABCDE"}, HTTP_X_CSRFTOKEN=self.csrf_token)
        self.assertEqual(response.status_code, 503)
        urlopen.assert_not_called()

    @patch("passwords.views.urlopen")
    def test_reports_upstream_failure_without_exposing_prefix(self, urlopen):
        urlopen.side_effect = URLError("failed")
        response = self.post_range({"prefix": "ABCDE"}, HTTP_X_CSRFTOKEN=self.csrf_token)
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("ABCDE", response.content.decode())
        self.assertIn("no-store", response.headers["Cache-Control"])

    @patch("passwords.views.urlopen")
    def test_rejects_empty_oversized_and_non_ascii_responses(self, urlopen):
        for content in (b"", b"x" * (256 * 1024 + 1), b"\xff"):
            with self.subTest(size=len(content)):
                urlopen.return_value = io.BytesIO(content)
                response = self.post_range({"prefix": "ABCDE"}, HTTP_X_CSRFTOKEN=self.csrf_token)
                self.assertEqual(response.status_code, 502)


class GlobalRateLimitTests(SimpleTestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        path = Path(directory.name) / "rate.sqlite3"
        database = patch("passwords.rate_limit.DATABASE_PATH", path)
        database.start()
        self.addCleanup(database.stop)

    @patch("passwords.rate_limit.time")
    def test_allows_one_request_per_second(self, clock):
        clock.time.side_effect = [100, 100.9, 101]
        self.assertEqual(seconds_until_allowed(), 0)
        self.assertEqual(seconds_until_allowed(), 1)
        self.assertEqual(seconds_until_allowed(), 0)

    @patch("passwords.rate_limit.time")
    def test_concurrent_requests_share_one_limit(self, clock):
        clock.time.return_value = 100
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda _: seconds_until_allowed(), range(8)))
        self.assertEqual(results.count(0), 1)
        self.assertEqual(results.count(1), 7)
