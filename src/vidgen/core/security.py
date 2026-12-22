from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from vidgen.core.config import get_settings

bearer_scheme = HTTPBearer()

ACCESS_TOKEN_TTL = timedelta(days=7)


def create_access_token(claims: dict) -> str:
    settings = get_settings()
    payload = {**claims, "exp": datetime.now(timezone.utc) + ACCESS_TOKEN_TTL}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict:
    settings = get_settings()
    try:
        return jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        ) from error


def get_current_user_claims(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    payload = decode_token(credentials.credentials)
    if not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is missing the user id",
        )
    return payload


def get_current_user_id(claims: dict = Depends(get_current_user_claims)) -> str:
    return claims["sub"]


CurrentUserId = Annotated[str, Depends(get_current_user_id)]
