# backend/auth/routes.py

from fastapi import APIRouter, HTTPException, Depends, status

from backend.auth.models import SignupRequest, LoginRequest, TokenResponse, UserPublic, CurrentUser
from backend.auth.security import hash_password, verify_password, create_access_token
from backend.auth.dependencies import get_current_user
from backend.db.mongo_client import create_user, get_user_by_email

router = APIRouter()

@router.post("/signup", response_model=TokenResponse)
async def signup(payload: SignupRequest):
    existing = await get_user_by_email(payload.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    hashed = hash_password(payload.password)
    user_doc = await create_user(payload.email, hashed)

    token = create_access_token(user_id=user_doc["_id"], email=user_doc["email"])
    return TokenResponse(
        access_token=token,
        user=UserPublic(
            id=user_doc["_id"], email=user_doc["email"], created_at=user_doc["created_at"]
        ),
    )

@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    user_doc = await get_user_by_email(payload.email)
    if not user_doc or not verify_password(payload.password, user_doc["hashed_password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    token = create_access_token(user_id=user_doc["_id"], email=user_doc["email"])
    return TokenResponse(
        access_token=token,
        user=UserPublic(
            id=user_doc["_id"], email=user_doc["email"], created_at=user_doc["created_at"]
        ),
    )

@router.get("/me", response_model=UserPublic)
async def get_me(current_user: CurrentUser = Depends(get_current_user)):
    user_doc = await get_user_by_email(current_user.email)
    if not user_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserPublic(id=user_doc["_id"], email=user_doc["email"], created_at=user_doc["created_at"])