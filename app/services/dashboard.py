from app.core.constants import WorkspaceRole
from app.repositories.task import task_repo
from app.repositories.list import list_repo
from app.repositories.space import space_repo
from app.repositories.workspace_member import workspace_member_repo
from app.services.workspace import require_workspace_role


async def get_workspace_stats(workspace_id: str, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)

    total_tasks = await task_repo.count({"workspace_id": workspace_id})
    total_spaces = await space_repo.count({"workspace_id": workspace_id})
    total_lists = await list_repo.count({"workspace_id": workspace_id})
    total_members = await workspace_member_repo.count({"workspace_id": workspace_id})

    # Tasks by status
    pipeline_status = [
        {"$match": {"workspace_id": workspace_id, "is_deleted": False}},
        {"$group": {"_id": "$status.key", "count": {"$sum": 1}}},
    ]
    status_cursor = task_repo.collection.aggregate(pipeline_status)
    tasks_by_status = {r["_id"]: r["count"] async for r in status_cursor}

    # Tasks by priority
    pipeline_priority = [
        {"$match": {"workspace_id": workspace_id, "is_deleted": False}},
        {"$group": {"_id": "$priority", "count": {"$sum": 1}}},
    ]
    priority_cursor = task_repo.collection.aggregate(pipeline_priority)
    tasks_by_priority = {r["_id"]: r["count"] async for r in priority_cursor}

    # Tasks by assignee
    pipeline_assignee = [
        {"$match": {"workspace_id": workspace_id, "is_deleted": False}},
        {"$unwind": "$assignees"},
        {"$group": {"_id": "$assignees", "count": {"$sum": 1}}},
    ]
    assignee_cursor = task_repo.collection.aggregate(pipeline_assignee)
    tasks_by_assignee = {r["_id"]: r["count"] async for r in assignee_cursor}

    # Overdue tasks
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    overdue = await task_repo.count({
        "workspace_id": workspace_id,
        "due_date": {"$lt": now},
        "status.key": {"$ne": "DONE"},
    })

    return {
        "total_tasks": total_tasks,
        "total_spaces": total_spaces,
        "total_lists": total_lists,
        "total_members": total_members,
        "tasks_by_status": tasks_by_status,
        "tasks_by_priority": tasks_by_priority,
        "tasks_by_assignee": tasks_by_assignee,
        "overdue_tasks": overdue,
    }