import time

import pytest

from adapters.http.dependencies.oauth_state import OAuthStatePayload, OAuthStateSigner
from domain.exceptions import InvalidOperationError


def test_oauth_state_roundtrip() -> None:
    signer = OAuthStateSigner(secret="test-secret", ttl_seconds=60)
    token = signer.dumps(OAuthStatePayload(role="PLAYER", iat=int(time.time())))

    payload = signer.loads(token)

    assert payload.role == "PLAYER"


def test_oauth_state_invalid_signature() -> None:
    signer = OAuthStateSigner(secret="test-secret", ttl_seconds=60)
    token = signer.dumps(OAuthStatePayload(role="GM", iat=int(time.time())))
    tampered = f"{token}broken"

    with pytest.raises(InvalidOperationError):
        signer.loads(tampered)


def test_oauth_state_expired() -> None:
    signer = OAuthStateSigner(secret="test-secret", ttl_seconds=1)
    token = signer.dumps(OAuthStatePayload(role="PLAYER", iat=int(time.time()) - 5))

    with pytest.raises(InvalidOperationError):
        signer.loads(token)
