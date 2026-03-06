import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass

from domain.exceptions import InvalidOperationError


@dataclass
class OAuthStatePayload:
    role: str
    iat: int


class OAuthStateSigner:
    def __init__(self, secret: str, ttl_seconds: int = 600):
        self._secret = secret.encode("utf-8")
        self._ttl_seconds = ttl_seconds

    def dumps(self, payload: OAuthStatePayload) -> str:
        data = json.dumps(
            {"role": payload.role, "iat": payload.iat},
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        encoded = base64.urlsafe_b64encode(data).decode("utf-8")
        signature = hmac.new(
            self._secret, encoded.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        return f"{encoded}.{signature}"

    def loads(self, token: str) -> OAuthStatePayload:
        try:
            encoded, signature = token.split(".", maxsplit=1)
        except ValueError as exc:
            raise InvalidOperationError("Invalid OAuth state") from exc

        expected = hmac.new(
            self._secret, encoded.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise InvalidOperationError("Invalid OAuth state signature")

        payload_bytes = base64.urlsafe_b64decode(encoded.encode("utf-8"))
        payload_dict = json.loads(payload_bytes.decode("utf-8"))
        payload = OAuthStatePayload(
            role=str(payload_dict["role"]),
            iat=int(payload_dict["iat"]),
        )

        now = int(time.time())
        if now - payload.iat > self._ttl_seconds:
            raise InvalidOperationError("OAuth state expired")
        return payload
