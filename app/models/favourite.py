from datetime import datetime, timezone
from bson import ObjectId


def new_favourite(workspace_id: str, user_id: str, entity_type: str, entity_id: str) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "user_id": user_id,
        "entity_type": entity_type,  # "space", "list", "task"
        "entity_id": entity_id,
        "created_at": now,
        "is_deleted": False,
    }