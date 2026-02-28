from datetime import datetime, timezone
from bson import ObjectId


def new_workspace(name: str, slug: str, owner_id: str, created_by: str, description: str = None) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "name": name,
        "slug": slug,
        "description": description,
        "owner_user_id": owner_id,
        "plan": "INTERNAL",
        "settings": {"timezone": None, "locale": None},
        "created_at": now,
        "updated_at": now,
        "created_by": created_by,
        "updated_by": created_by,
        "is_deleted": False,
    }