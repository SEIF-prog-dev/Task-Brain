from typing import List

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate, WorkspaceResponse
from app.schemas.workspace_member import MemberInvite, MemberUpdateRole, MemberResponse
from app.services import workspace as ws_service

router = APIRouter()


def _ws_resp(ws: dict) -> dict:
    return {
        "id": ws["_id"], "name": ws["name"], "slug": ws.get("slug"),
        "description": ws.get("description"), "owner_user_id": ws["owner_user_id"],
        "plan": ws.get("plan"), "settings": ws.get("settings", {}),
        "created_at": ws["created_at"], "updated_at": ws["updated_at"],
    }


def _member_resp(m: dict) -> dict:
    return {
        "id": m["_id"], "workspace_id": m["workspace_id"], "user_id": m["user_id"],
        "role": m["role"], "status": m.get("status"),
        "joined_at": m.get("joined_at"),
        "username": m.get("username"), "email": m.get("email"),
    }


@router.post("/", response_model=WorkspaceResponse, status_code=201)
async def create(data: WorkspaceCreate, user: dict = Depends(get_current_user)):
    ws = await ws_service.create_workspace(data.model_dump(), user["_id"])
    return _ws_resp(ws)


@router.get("/", response_model=List[WorkspaceResponse])
async def list_all(skip: int = Query(0), limit: int = Query(20), user: dict = Depends(get_current_user)):
    items = await ws_service.list_user_workspaces(user["_id"], skip, limit)
    return [_ws_resp(ws) for ws in items]


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_one(workspace_id: str, user: dict = Depends(get_current_user)):
    ws = await ws_service.get_workspace(workspace_id, user["_id"])
    return _ws_resp(ws)


@router.patch("/{workspace_id}", response_model=WorkspaceResponse)
async def update(workspace_id: str, data: WorkspaceUpdate, user: dict = Depends(get_current_user)):
    ws = await ws_service.update_workspace(workspace_id, data.model_dump(exclude_unset=True), user["_id"])
    return _ws_resp(ws)


@router.delete("/{workspace_id}", status_code=204)
async def delete(workspace_id: str, user: dict = Depends(get_current_user)):
    await ws_service.delete_workspace(workspace_id, user["_id"])


# ── Members ───────────────────────────────────
@router.get("/{workspace_id}/members", response_model=List[MemberResponse])
async def list_members(workspace_id: str, user: dict = Depends(get_current_user)):
    members = await ws_service.list_members(workspace_id, user["_id"])
    return [_member_resp(m) for m in members]


@router.get("/{workspace_id}/members/search")
async def search_members(
    workspace_id: str,
    q: str = Query(..., min_length=1),
    limit: int = Query(5, ge=1, le=20),
    user: dict = Depends(get_current_user),
):
    from app.core.constants import WorkspaceRole
    from app.core.database import get_db

    await ws_service.require_workspace_role(workspace_id, user["_id"], WorkspaceRole.GUEST)
    db = get_db()

    members = await db.workspace_members.find(
        {"workspace_id": workspace_id, "is_deleted": False}
    ).to_list(length=100)

    user_ids = [m["user_id"] for m in members]

    users = await db.users.find({
        "_id": {"$in": user_ids},
        "username": {"$regex": f"^{q}", "$options": "i"},
        "is_deleted": False
    }).limit(limit).to_list(length=limit)

    return [
        {"id": u["_id"], "username": u["username"], "email": u.get("email")}
        for u in users
    ]


@router.post("/{workspace_id}/members", response_model=MemberResponse, status_code=201)
async def invite_member(workspace_id: str, data: MemberInvite, user: dict = Depends(get_current_user)):
    m = await ws_service.invite_member(workspace_id, data.model_dump(), user["_id"])
    return _member_resp(m)


@router.patch("/{workspace_id}/members/{target_user_id}/role")
async def update_role(workspace_id: str, target_user_id: str, data: MemberUpdateRole, user: dict = Depends(get_current_user)):
    await ws_service.update_member_role(workspace_id, target_user_id, data.role, user["_id"])
    return {"message": "Role updated"}


@router.delete("/{workspace_id}/members/{target_user_id}", status_code=204)
async def remove_member(workspace_id: str, target_user_id: str, user: dict = Depends(get_current_user)):
    await ws_service.remove_member(workspace_id, target_user_id, user["_id"])