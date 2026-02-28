from app.core.exceptions import BadRequestError, UnauthorizedError
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.models.user import new_user
from app.models.workspace_member import new_workspace_member
from app.repositories.user import user_repo
from app.core.constants import WorkspaceRole


def _user_response(user: dict) -> dict:
    return {
        "id": user["_id"],
        "email": user["email"],
        "username": user["username"],
        "avatar_url": user.get("avatar_url"),
        "is_active": user.get("is_active", True),
        "created_at": user["created_at"],
    }


def _token_response(user: dict) -> dict:
    return {
        "access_token": create_access_token(user["_id"]),
        "refresh_token": create_refresh_token(user["_id"]),
        "token_type": "bearer",
        "user": _user_response(user),
    }


async def register(email: str, username: str, password: str) -> dict:
    existing = await user_repo.get_by_email(email)
    if existing:
        raise BadRequestError("Email already registered")

    user = new_user(email, username, hash_password(password))
    await user_repo.create(user)
    return _token_response(user)


async def login(email: str, password: str) -> dict:
    user = await user_repo.get_by_email(email)
    if not user or not verify_password(password, user["hashed_password"]):
        raise UnauthorizedError("Invalid email or password")
    if not user.get("is_active", True):
        raise UnauthorizedError("Account deactivated")
    return _token_response(user)


async def refresh(refresh_token: str) -> dict:
    payload = decode_token(refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise UnauthorizedError("Invalid refresh token")

    user = await user_repo.get_by_id(payload["sub"])
    if not user:
        raise UnauthorizedError("User not found")
    return _token_response(user)
