# backend/auth/dependencies.py

from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.auth.security import decode_access_token
from backend.auth.models import CurrentUser

bearer_scheme = HTTPBearer(auto_error=False)

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
) -> CurrentUser:
    """FastAPI dependency: protects a route, injects the logged-in user.
    Raises 401 if no valid token was provided."""
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    return CurrentUser(user_id=payload["sub"], email=payload["email"])

def get_current_user_from_token_string(token: str) -> CurrentUser:
    """Same verification logic, but for contexts with no Authorization header available —
    specifically, the SSE streaming endpoint, where the token arrives as a query parameter."""
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return CurrentUser(user_id=payload["sub"], email=payload["email"])