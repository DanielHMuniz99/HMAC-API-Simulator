from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time


def _base64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def generate_jwt(secret: str, api_key: str, method: str, endpoint: str, body: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "apiKey": api_key,
        "method": method,
        "endpoint": endpoint,
        "body": body,
        "iat": int(time.time()),
    }

    encoded_header = _base64url_encode(
        json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )
    encoded_payload = _base64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    )

    signing_input = f"{encoded_header}.{encoded_payload}"
    signature = hmac.new(secret.encode("utf-8"), signing_input.encode("utf-8"), hashlib.sha256).digest()
    return f"{signing_input}.{_base64url_encode(signature)}"
