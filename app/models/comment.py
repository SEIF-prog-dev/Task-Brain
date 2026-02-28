from datetime import datetime, timezone
from bson import ObjectId


def new_comment(
    workspace_id: str,
    task_id: str,
    author_user_id: str,
    body: str,
    mentions: list = None,
    attachments: list = None,
) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "task_id": task_id,
        "author_user_id": author_user_id,
        "body": body,
        "mentions": mentions or [],
        "attachments": attachments or [],
        "created_at": now,
        "updated_at": now,
        "created_by": author_user_id,
        "updated_by": author_user_id,
        "is_deleted": False,
    }