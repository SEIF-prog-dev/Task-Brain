from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.schemas.user import UserCreate, LoginRequest, RefreshRequest, TokenResponse, UserResponse, UserUpdate
from app.services import auth as auth_service
from app.repositories.user import user_repo

router = APIRouter()


@router.post("/register", response_model=TokenResponse)
async def register(data: UserCreate):
    return await auth_service.register(data.email, data.username, data.password)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest):
    return await auth_service.login(data.email, data.password)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest):
    return await auth_service.refresh(data.refresh_token)


@router.get("/me", response_model=UserResponse)
async def get_me(user: dict = Depends(get_current_user)):
    return {
        "id": user["_id"],
        "email": user["email"],
        "username": user["username"],
        "avatar_url": user.get("avatar_url"),
        "is_active": user.get("is_active", True),
        "created_at": user["created_at"],
    }


@router.patch("/me", response_model=UserResponse)
async def update_me(data: UserUpdate, user: dict = Depends(get_current_user)):
    clean = {k: v for k, v in data.model_dump().items() if v is not None}
    if clean:
        updated = await user_repo.update(user["_id"], clean)
    else:
        updated = user
    return {
        "id": updated["_id"],
        "email": updated["email"],
        "username": updated["username"],
        "avatar_url": updated.get("avatar_url"),
        "is_active": updated.get("is_active", True),
        "created_at": updated["created_at"],
    }
