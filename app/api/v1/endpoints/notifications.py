from typing import List

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.notification import NotificationResponse
from app.services import notification as notif_service

router = APIRouter()


def _resp(n: dict) -> dict:
    return {
        "id": n["_id"], "workspace_id": n["workspace_id"],
        "owner_user_id": n["owner_user_id"], "type": n["type"],
        "title": n["title"], "payload": n.get("payload", {}),
        "is_read": n["is_read"], "read_at": n.get("read_at"),
        "created_at": n["created_at"],
    }


@router.get("/", response_model=List[NotificationResponse])
async def list_notifications(
    workspace_id: str,
    unread_only: bool = Query(False),
    skip: int = Query(0),
    limit: int = Query(20),
    user: dict = Depends(get_current_user),
):
    items = await notif_service.get_user_notifications(workspace_id, user["_id"], unread_only, skip, limit)
    return [_resp(n) for n in items]


@router.post("/{notif_id}/read")
async def mark_read(workspace_id: str, notif_id: str, user: dict = Depends(get_current_user)):
    await notif_service.mark_as_read(workspace_id, notif_id, user["_id"])
    return {"message": "Marked as read"}


@router.post("/read-all")
async def mark_all_read(workspace_id: str, user: dict = Depends(get_current_user)):
    count = await notif_service.mark_all_as_read(workspace_id, user["_id"])
    return {"marked_read": count}