from typing import List

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.core.database import get_db
from app.schemas.event import EventResponse
from app.services.mock_data import generate_mock_data

router = APIRouter()


@router.post("/mock/seed")
async def seed_mock_data():
    result = await generate_mock_data()
    return result


@router.post("/mock/reset")
async def reset_data():
    db = get_db()
    collections = ["users", "workspaces", "workspace_members", "spaces",
                    "lists", "tasks", "comments", "notifications", "events"]
    for col in collections:
        await db[col].delete_many({})
    return {"message": "All collections cleared"}


@router.get("/mock/status")
async def mock_status():
    db = get_db()
    collections = ["users", "workspaces", "workspace_members", "spaces",
                    "lists", "tasks", "comments", "notifications", "events"]
    counts = {}
    for col in collections:
        counts[col] = await db[col].count_documents({})
    return counts


@router.get("/workspaces/{workspace_id}/events", response_model=List[EventResponse])
async def list_events(
    workspace_id: str,
    skip: int = Query(0),
    limit: int = Query(50),
    user: dict = Depends(get_current_user),
):
    from app.repositories.event import event_repo
    items = await event_repo.get_by_workspace(workspace_id, skip, limit)
    return [
        {
            "id": e["_id"], "workspace_id": e["workspace_id"],
            "actor_user_id": e["actor_user_id"], "type": e["type"],
            "entity": e.get("entity", {}), "data": e.get("data", {}),
            "created_at": e["created_at"],
        }
        for e in items
    ]