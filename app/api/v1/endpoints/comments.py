from typing import List

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse
from app.services import comment as comment_service

router = APIRouter()


def _resp(c: dict) -> dict:
    return {
        "id": c["_id"], "workspace_id": c["workspace_id"],
        "task_id": c["task_id"], "author_user_id": c["author_user_id"],
        "body": c["body"], "mentions": c.get("mentions", []),
        "attachments": c.get("attachments", []),
        "created_at": c["created_at"], "updated_at": c["updated_at"],
        "created_by": c.get("created_by"), "updated_by": c.get("updated_by"),
    }


@router.post("/", response_model=CommentResponse, status_code=201)
async def create(workspace_id: str, task_id: str, data: CommentCreate, user: dict = Depends(get_current_user)):
    comment = await comment_service.create_comment(workspace_id, task_id, data.model_dump(), user["_id"])
    return _resp(comment)


@router.get("/", response_model=List[CommentResponse])
async def list_all(workspace_id: str, task_id: str, skip: int = Query(0), limit: int = Query(50), user: dict = Depends(get_current_user)):
    items = await comment_service.list_comments(workspace_id, task_id, user["_id"], skip, limit)
    return [_resp(c) for c in items]


@router.patch("/{comment_id}", response_model=CommentResponse)
async def update(workspace_id: str, task_id: str, comment_id: str, data: CommentUpdate, user: dict = Depends(get_current_user)):
    return _resp(await comment_service.update_comment(workspace_id, comment_id, data.model_dump(), user["_id"]))


@router.delete("/{comment_id}", status_code=204)
async def delete(workspace_id: str, task_id: str, comment_id: str, user: dict = Depends(get_current_user)):
    await comment_service.delete_comment(workspace_id, comment_id, user["_id"])