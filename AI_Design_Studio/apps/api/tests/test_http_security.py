import time
from types import SimpleNamespace
from typing import Any
from uuid import uuid4

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI
from studio_api.app import create_app
from studio_api.auth import TokenVerifier
from studio_api.errors import ApiError
from studio_api.settings import ApiSettings

ISSUER = "http://auth.test/auth/v1"
KEY = ec.generate_private_key(ec.SECP256R1())
VERIFIER = TokenVerifier(
    issuer=ISSUER, keys=SimpleNamespace(get_signing_key_from_jwt=lambda _: KEY.public_key())
)


def token(key: Any = KEY, algorithm: str = "ES256", **changes: Any) -> str:
    now = int(time.time())
    claims = {
        "sub": str(uuid4()),
        "iss": ISSUER,
        "aud": "authenticated",
        "iat": now,
        "exp": now + 60,
    } | changes
    return jwt.encode({k: v for k, v in claims.items() if v is not None}, key, algorithm=algorithm)


def app(environment: Any = "production") -> FastAPI:
    settings = ApiSettings(
        environment=environment,
        api_database_url="postgresql://x@127.0.0.1:1/x",
        supabase_url="http://auth.test",
    )
    return create_app(settings, verifier=VERIFIER)


def client(application: FastAPI) -> httpx.AsyncClient:
    transport = httpx.ASGITransport(app=application, raise_app_exceptions=False)
    return httpx.AsyncClient(transport=transport, base_url="http://api.test")


async def test_valid_token_is_accepted() -> None:
    user = uuid4()
    assert await VERIFIER.verify(token(sub=str(user))) == user


def _hmac_with_public_key() -> str:
    """Algorithm confusion: sign with HS256, using the public key as the secret."""
    import base64
    import hashlib
    import hmac
    import json

    pem = KEY.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    now = int(time.time())
    claims = {"sub": str(uuid4()), "iss": ISSUER, "aud": "authenticated", "iat": now}
    parts = [{"alg": "HS256", "typ": "JWT"}, claims | {"exp": now + 60}]
    body = b".".join(base64.urlsafe_b64encode(json.dumps(p).encode()).rstrip(b"=") for p in parts)
    mac = base64.urlsafe_b64encode(hmac.new(pem, body, hashlib.sha256).digest()).rstrip(b"=")
    return (body + b"." + mac).decode()


@pytest.mark.parametrize(
    "bad",
    [
        "not-a-token",
        token(exp=int(time.time()) - 60),
        token(iss="http://evil.test/auth/v1"),
        token(aud="anon"),
        token(sub=None),
        token(sub="not-a-uuid"),
        token(key=ec.generate_private_key(ec.SECP256R1())),
        token(key=None, algorithm="none"),
        _hmac_with_public_key(),
    ],
    ids=["garbage", "expired", "issuer", "audience", "no-sub", "bad-sub", "key", "none", "hs256"],
)
async def test_bad_tokens_are_refused(bad: str) -> None:
    with pytest.raises(ApiError) as caught:
        await VERIFIER.verify(bad)
    assert caught.value.status == 401


async def test_every_v1_route_requires_a_token() -> None:
    application = app("development")
    paths = application.openapi()["paths"]
    checked = 0
    async with client(application) as http:
        for path, operations in paths.items():
            if not path.startswith("/v1"):
                continue
            url = path
            for name in ("org_id", "project_id", "run_id", "approval_id"):
                url = url.replace(f"{{{name}}}", str(uuid4()))
            for method in operations:
                response = await http.request(method, url, json={})
                assert response.status_code == 401, f"{method} {path}"
                checked += 1
    assert checked >= 11


async def test_errors_carry_a_request_id_and_hide_internals() -> None:
    async with client(app()) as http:
        response = await http.get("/readyz", headers={"X-Request-ID": "bad id\\n"})
        assert response.status_code == 503
        body = response.json()
        assert body["code"] == "database_unavailable"
        assert body["request_id"] == response.headers["x-request-id"] != "bad id\\n"
        assert "127.0.0.1" not in response.text
        invalid = await http.post(
            "/v1/organizations",
            json={"name": "x", "slug": "SECRET VALUE"},
            headers={"Authorization": f"Bearer {token()}"},
        )
        assert invalid.status_code == 422
        assert "slug" in invalid.json()["detail"]
        assert "SECRET VALUE" not in invalid.text


async def test_large_bodies_are_refused() -> None:
    async with client(app()) as http:
        response = await http.post(
            "/v1/organizations",
            content=b"x" * 70_000,
            headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"},
        )
    assert response.status_code == 413
    assert response.json()["code"] == "body_too_large"


async def test_docs_are_only_served_in_development() -> None:
    async with client(app()) as http:
        assert (await http.get("/openapi.json")).status_code == 404
