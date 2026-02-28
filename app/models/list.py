from datetime import datetime, timezone
from bson import ObjectId


DEFAULT_STATUSES = [
    {"key": "TODO", "label": "To Do", "order": 10},
    {"key": "DOING", "label": "Doing", "order": 20},
    {"key": "DONE", "label": "Done", "order": 30},
]


def new_list(
    workspace_id: str,
    space_id: str,
    name: str,
    created_by: str,
    description: str = None,
    statuses: list = None,
    order: int = 1000,
) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "space_id": space_id,
        "name": name,
        "description": description,
        "statuses": statuses or DEFAULT_STATUSES,
        "order": order,
        "created_at": now,
        "updated_at": now,
        "created_by": created_by,
        "updated_by": created_by,
        "is_deleted": False,
    }