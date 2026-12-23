"""Verifies Supabase access tokens with the project's public keys."""

import asyncio
from typing import Annotated, Any, Protocol, Self
from uuid import UUID

import jwt
from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from studio_api.errors import ApiError

# Asymmetric only. Accepting HS256 would let anyone holding the public key forge tokens.
ALGORITHMS = ["ES256", "RS256"]


class KeySource(Protocol):
    def get_signing_key_from_jwt(self, token: str) -> Any: ...


class TokenVerifier:
    def __init__(self, *, issuer: str, keys: KeySource) -> None:
        self._issuer = issuer
        self._keys = keys

    @classmethod
    def from_jwks_url(cls, issuer: str, url: str) -> Self:
        return cls(issuer=issuer, keys=PyJWKClient(url, cache_keys=True, lifespan=600, timeout=5))

    async def verify(self, token: str) -> UUID:
        try:
            # Reads the key set over the network on a cache miss, so keep it off the event loop.
            key = await asyncio.to_thread(self._keys.get_signing_key_from_jwt, token)
            claims = jwt.decode(
                token,
                key,
                algorithms=ALGORITHMS,
                audience="authenticated",
                issuer=self._issuer,
                leeway=10,
                options={"require": ["exp", "iat", "sub", "aud", "iss"]},
            )
            if claims.get("is_anonymous"):
                raise ApiError(403, "anonymous_user", "Sign in with an account to continue")
            return UUID(claims["sub"])
        except jwt.PyJWKClientConnectionError as exc:
            raise ApiError(503, "auth_unavailable", "Sign-in service is unavailable") from exc
        except (jwt.PyJWTError, ValueError) as exc:
            raise ApiError(401, "invalid_token", "Sign in again to continue") from exc


_bearer = HTTPBearer(auto_error=False, description="Supabase access token")


async def current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> UUID:
    if credentials is None:
        raise ApiError(401, "missing_token", "Sign in to continue")
    verifier: TokenVerifier = request.app.state.verifier
    return await verifier.verify(credentials.credentials)


CurrentUser = Annotated[UUID, Depends(current_user)]
