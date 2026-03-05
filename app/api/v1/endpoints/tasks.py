from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusUpdate, TaskResponse
from app.services import task as task_service

router = APIRouter()


def _resp(t: dict) -> dict:
    return {
        "id": t["_id"], "title": t["title"], "description": t.get("description"),
        "workspace_id": t["workspace_id"], "space_id": t["space_id"],
        "list_id": t["list_id"], "status": t["status"],
        "priority": t.get("priority"), "assignees": t.get("assignees", []),
        "tags": t.get("tags", []), "due_date": t.get("due_date"),
        "start_date": t.get("start_date"), "position": t.get("position", 0),
        "parent_task_id": t.get("parent_task_id"),
        "subtasks_count": t.get("subtasks_count", 0),
        "created_at": t["created_at"], "updated_at": t["updated_at"],
        "created_by": t.get("created_by"), "updated_by": t.get("updated_by"),
    }


@router.post("/", response_model=TaskResponse, status_code=201)
async def create(workspace_id: str, data: TaskCreate, user: dict = Depends(get_current_user)):
    task = await task_service.create_task(workspace_id, data.model_dump(), user["_id"])
    return _resp(task)


@router.get("/", response_model=List[TaskResponse])
async def list_tasks(
    workspace_id: str,
    list_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    assignee_id: Optional[str] = Query(None),
    tag: Optional[str] = Query(None),
    skip: int = Query(0),
    limit: int = Query(50),
    user: dict = Depends(get_current_user),
):
    filters = {
        "list_id": list_id, "status": status, "priority": priority,
        "assignee_id": assignee_id, "tag": tag,
    }
    items = await task_service.filter_tasks(workspace_id, user["_id"], filters, skip, limit)
    return [_resp(t) for t in items]

@router.get("/paginated")
async def list_tasks_paginated(
    workspace_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    list_id: Optional[str] = Query(None),
    space_id: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    assignee_id: Optional[str] = Query(None),
    user: dict = Depends(get_current_user),
):
    filters = {
        "list_id": list_id, "space_id": space_id,
        "status": status, "priority": priority,
        "assignee_id": assignee_id,
    }
    result = await task_service.list_tasks_paginated(workspace_id, user["_id"], page, page_size, filters)
    result["data"] = [_resp(t) for t in result["data"]]
    return result


@router.get("/search")
async def search(
    workspace_id: str,
    q: str = Query(..., min_length=1),
    skip: int = Query(0),
    limit: int = Query(20),
    user: dict = Depends(get_current_user),
):
    items = await task_service.search_tasks(workspace_id, q, user["_id"], skip, limit)
    return [_resp(t) for t in items]


@router.get("/{task_id}", response_model=TaskResponse)
async def get_one(workspace_id: str, task_id: str, user: dict = Depends(get_current_user)):
    return _resp(await task_service.get_task(workspace_id, task_id, user["_id"]))


@router.patch("/{task_id}", response_model=TaskResponse)
async def update(workspace_id: str, task_id: str, data: TaskUpdate, user: dict = Depends(get_current_user)):
    return _resp(await task_service.update_task(workspace_id, task_id, data.model_dump(exclude_unset=True), user["_id"]))


@router.patch("/{task_id}/status", response_model=TaskResponse)
async def update_status(workspace_id: str, task_id: str, data: TaskStatusUpdate, user: dict = Depends(get_current_user)):
    return _resp(await task_service.update_task_status(workspace_id, task_id, data.status.model_dump(), user["_id"]))


@router.delete("/{task_id}", status_code=204)
async def delete(workspace_id: str, task_id: str, user: dict = Depends(get_current_user)):
    await task_service.delete_task(workspace_id, task_id, user["_id"])


# ── Subtasks ──────────────────────────────────
@router.get("/{task_id}/subtasks", response_model=List[TaskResponse])
async def list_subtasks(workspace_id: str, task_id: str, user: dict = Depends(get_current_user)):
    items = await task_service.list_subtasks(workspace_id, task_id, user["_id"])
    return [_resp(t) for t in items]


@router.post("/{task_id}/subtasks", response_model=TaskResponse, status_code=201)
async def create_subtask(workspace_id: str, task_id: str, data: TaskCreate, user: dict = Depends(get_current_user)):
    d = data.model_dump()
    d["parent_task_id"] = task_id
    task = await task_service.create_task(workspace_id, d, user["_id"])
    return _resp(task)


@router.get("/{task_id}/activity")
async def task_activity(
    workspace_id: str,
    task_id: str,
    skip: int = Query(0),
    limit: int = Query(20),
    user: dict = Depends(get_current_user),
):
    from app.services.workspace import require_workspace_role
    from app.core.constants import WorkspaceRole
    from app.repositories.event import event_repo

    await require_workspace_role(workspace_id, user["_id"], WorkspaceRole.GUEST)
    items = await event_repo.get_by_entity("task", task_id, skip, limit)
    return [
        {
            "id": e["_id"], "type": e["type"],
            "actor_user_id": e["actor_user_id"],
            "data": e.get("data", {}),
            "created_at": e["created_at"],
        }
        for e in items
    ]