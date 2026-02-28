from datetime import datetime, timezone
from bson import ObjectId


def new_task(
    workspace_id: str,
    space_id: str,
    list_id: str,
    title: str,
    created_by: str,
    description: str = None,
    priority: str = None,
    assignees: list = None,
    tags: list = None,
    due_date: datetime = None,
    start_date: datetime = None,
    parent_task_id: str = None,
    position: int = 1000,
) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "space_id": space_id,
        "list_id": list_id,
        "title": title,
        "description": description,
        "status": {"key": "TODO", "label": "To Do"},
        "priority": priority,
        "assignees": assignees or [],
        "tags": tags or [],
        "due_date": due_date,
        "start_date": start_date,
        "position": position,
        "parent_task_id": parent_task_id,
        "subtasks_count": 0,
        "watchers": [],
        "last_activity_at": None,
        "created_at": now,
        "updated_at": now,
        "created_by": created_by,
        "updated_by": created_by,
        "is_deleted": False,
    }