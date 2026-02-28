from datetime import datetime, timezone
from bson import ObjectId


def new_space(
    workspace_id: str,
    name: str,
    created_by: str,
    description: str = None,
    color: str = None,
    order: int = 1000,
) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "name": name,
        "description": description,
        "color": color,
        "order": order,
        "created_at": now,
        "updated_at": now,
        "created_by": created_by,
        "updated_by": created_by,
        "is_deleted": False,
    }