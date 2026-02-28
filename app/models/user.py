from datetime import datetime, timezone
from typing import Optional
from bson import ObjectId


def new_user(email: str, username: str, hashed_password: str) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "email": email,
        "username": username,
        "hashed_password": hashed_password,
        "avatar_url": None,
        "is_active": True,
        "is_deleted": False,
        "created_at": now,
        "updated_at": now,
    }