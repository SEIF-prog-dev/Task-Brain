from datetime import datetime, timezone
from bson import ObjectId

from app.core.constants import NotificationType


def new_notification(
    workspace_id: str,
    owner_user_id: str,
    type: NotificationType,
    title: str,
    created_by: str,
    task_id: str = None,
    comment_id: str = None,
    from_user_id: str = None,
    status_key: str = None,
) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "owner_user_id": owner_user_id,
        "type": type.value,
        "title": title,
        "payload": {
            "task_id": task_id,
            "comment_id": comment_id,
            "from_user_id": from_user_id,
            "status_key": status_key,
        },
        "is_read": False,
        "read_at": None,
        "created_at": now,
        "updated_at": now,
        "created_by": created_by,
        "updated_by": created_by,
        "is_deleted": False,
    }