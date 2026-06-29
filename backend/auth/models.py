# backend/auth/models.py

from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserDocument(BaseModel):
    """Shape of a user as stored in MongoDB."""
    email: EmailStr
    hashed_password: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class UserPublic(BaseModel):
    """Safe-to-return user info — never includes the password hash."""
    id: str
    email: EmailStr
    created_at: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic

class CurrentUser(BaseModel):
    """What gets attached to a request once a token is verified."""
    user_id: str
    email: EmailStr