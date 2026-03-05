from app.core.constants import WorkspaceRole, EventType, NotificationType
from app.core.exceptions import NotFoundError, BadRequestError, ForbiddenError
from app.models.task import new_task
from app.models.event import new_event
from app.repositories.task import task_repo
from app.repositories.list import list_repo
from app.repositories.event import event_repo
from app.services.workspace import require_workspace_role
from app.services.realtime import broadcast_to_workspace
from app.services.notification import send_notification


async def create_task(workspace_id: str, data: dict, user_id: str) -> dict:
    member = await require_workspace_role(workspace_id, user_id, WorkspaceRole.MEMBER)

    lst = await list_repo.get_by_id(data["list_id"])
    if not lst or lst["workspace_id"] != workspace_id:
        raise NotFoundError("List")

    parent_task_id = data.get("parent_task_id")

    task = new_task(
        workspace_id=workspace_id,
        space_id=data["space_id"],
        list_id=data["list_id"],
        title=data["title"],
        created_by=user_id,
        description=data.get("description"),
        priority=data.get("priority"),
        assignees=data.get("assignees", []),
        tags=data.get("tags", []),
        due_date=data.get("due_date"),
        start_date=data.get("start_date"),
        parent_task_id=parent_task_id,
        position=data.get("position", 1000),
    )
    await task_repo.create(task)

    # Notify assigned members
    for assignee_id in task.get("assignees", []):
        if assignee_id != user_id:
            await send_notification(workspace_id, assignee_id, NotificationType.ASSIGNED,
                                    "You were assigned to a task", user_id, task_id=task["_id"])

    if parent_task_id:
        await task_repo.increment_subtask_count(parent_task_id, 1)

    evt = new_event(workspace_id, user_id, EventType.TASK_CREATED, "task", task["_id"], {"title": task["title"]})
    await event_repo.create(evt)
    await broadcast_to_workspace(workspace_id, "task.created", {"task_id": task["_id"], "title": task["title"]})

    return task


async def filter_tasks(workspace_id: str, user_id: str, filters: dict, skip=0, limit=50) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await task_repo.get_filtered(workspace_id, filters, skip, limit)


async def get_task(workspace_id: str, task_id: str, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    task = await task_repo.get_by_id(task_id)
    if not task or task["workspace_id"] != workspace_id:
        raise NotFoundError("Task")
    return task


async def update_task(workspace_id: str, task_id: str, data: dict, user_id: str) -> dict:
    member = await require_workspace_role(workspace_id, user_id, WorkspaceRole.MEMBER)
    task = await task_repo.get_by_id(task_id)
    if not task or task["workspace_id"] != workspace_id:
        raise NotFoundError("Task")

    clean = {k: v for k, v in data.items() if v is not None}
    if not clean:
        raise BadRequestError("No fields to update")
    clean["updated_by"] = user_id

    updated = await task_repo.update(task_id, clean)

    # Notify newly assigned members
    if "assignees" in clean:
        old_assignees = set(task.get("assignees", []))
        new_assignees = set(clean["assignees"])
        added = new_assignees - old_assignees
        for assignee_id in added:
            if assignee_id != user_id:
                await send_notification(workspace_id, assignee_id, NotificationType.ASSIGNED,
                                        "You were assigned to a task", user_id, task_id=task_id)

    evt = new_event(workspace_id, user_id, EventType.TASK_UPDATED, "task", task_id, {"changes": list(clean.keys())})
    await event_repo.create(evt)
    await broadcast_to_workspace(workspace_id, "task.updated", {"task_id": task_id})

    return updated


async def update_task_status(workspace_id: str, task_id: str, status: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.MEMBER)
    task = await task_repo.get_by_id(task_id)
    if not task or task["workspace_id"] != workspace_id:
        raise NotFoundError("Task")

    old_status = task["status"]
    updated = await task_repo.update(task_id, {"status": status, "updated_by": user_id})

    evt = new_event(workspace_id, user_id, EventType.TASK_STATUS_CHANGED, "task", task_id,
                    {"old_status": old_status, "new_status": status})
    await event_repo.create(evt)
    await broadcast_to_workspace(workspace_id, "task.updated", {"task_id": task_id, "old_status": old_status, "new_status": status})

    return updated


async def list_subtasks(workspace_id: str, parent_task_id: str, user_id: str) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await task_repo.get_subtasks(workspace_id, parent_task_id)


async def delete_task(workspace_id: str, task_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    task = await task_repo.get_by_id(task_id)
    if not task or task["workspace_id"] != workspace_id:
        raise NotFoundError("Task")

    if task.get("parent_task_id"):
        await task_repo.increment_subtask_count(task["parent_task_id"], -1)

    await task_repo.delete(task_id)

    evt = new_event(workspace_id, user_id, EventType.TASK_DELETED, "task", task_id)
    await event_repo.create(evt)
    await broadcast_to_workspace(workspace_id, "task.deleted", {"task_id": task_id})


async def search_tasks(workspace_id: str, query: str, user_id: str, skip=0, limit=20) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await task_repo.search(workspace_id, query, skip, limit)


async def list_tasks_paginated(workspace_id: str, user_id: str, page: int = 1, page_size: int = 10, filters: dict = None) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    query = {"workspace_id": workspace_id}
    if filters:
        if filters.get("list_id"):
            query["list_id"] = filters["list_id"]
        if filters.get("space_id"):
            query["space_id"] = filters["space_id"]
        if filters.get("assignee_id"):
            query["assignees"] = filters["assignee_id"]
        if filters.get("priority"):
            query["priority"] = filters["priority"]
        if filters.get("status"):
            query["status.key"] = filters["status"]
    return await task_repo.get_paginated(query, page, page_size, sort=[("created_at", -1)])