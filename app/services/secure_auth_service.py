"""
Secure authentication service with full JWT signature verification.

This module mirrors the logic of auth_service.py but enables
verify_signature=True, using the Supabase JWT secret from settings.
"""

from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt

from app.config import settings
from app.dependencies import get_db
from app.ports.database_port import DatabasePort

_bearer_scheme = HTTPBearer()


def verify_token_securely(token: str) -> str:
    """
    Decode and **verify** the Supabase JWT using the configured secret.

    Unlike _verify_token_locally in auth_service.py, this function:
      - Sets verify_signature=True
      - Passes settings.supabase_jwt_secret as the signing key
    """
    try:
        payload = jwt.decode(
            token,
            key=settings.supabase_jwt_secret,
            algorithms=["HS256"],
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": False,   # clock-skew tolerance
            },
            leeway=30,
        )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token missing user ID (sub claim)",
            )

        return user_id

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {e}",
        )


async def get_current_user_secure(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    db: DatabasePort = Depends(get_db),
) -> dict[str, Any]:
    """
    FastAPI dependency that decodes + verifies the JWT signature,
    then fetches the full user row from the database.
    """
    token = credentials.credentials
    user_id = verify_token_securely(token)

    user = await db.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found in public database (id mismatch)",
        )

    return user
