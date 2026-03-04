from typing import List

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.space import SpaceCreate, SpaceUpdate, SpaceResponse
from app.services import space as space_service

router = APIRouter()


def _resp(s: dict) -> dict:
    return {
        "id": s["_id"], "name": s["name"], "workspace_id": s["workspace_id"],
        "description": s.get("description"), "color": s.get("color"),
        "order": s.get("order", 0),
        "created_at": s["created_at"], "updated_at": s["updated_at"],
        "created_by": s.get("created_by"), "updated_by": s.get("updated_by"),
    }


@router.post("/", response_model=SpaceResponse, status_code=201)
async def create(workspace_id: str, data: SpaceCreate, user: dict = Depends(get_current_user)):
    space = await space_service.create_space(workspace_id, data.model_dump(), user["_id"])
    return _resp(space)


@router.get("/", response_model=List[SpaceResponse])
async def list_all(workspace_id: str, skip: int = Query(0), limit: int = Query(20), user: dict = Depends(get_current_user)):
    items = await space_service.list_spaces(workspace_id, user["_id"], skip, limit)
    return [_resp(s) for s in items]

@router.get("/paginated")
async def list_paginated(
    workspace_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    user: dict = Depends(get_current_user),
):
    result = await space_service.list_spaces_paginated(workspace_id, user["_id"], page, page_size)
    result["data"] = [_resp(s) for s in result["data"]]
    return result


@router.get("/{space_id}", response_model=SpaceResponse)
async def get_one(workspace_id: str, space_id: str, user: dict = Depends(get_current_user)):
    return _resp(await space_service.get_space(workspace_id, space_id, user["_id"]))


@router.patch("/{space_id}", response_model=SpaceResponse)
async def update(workspace_id: str, space_id: str, data: SpaceUpdate, user: dict = Depends(get_current_user)):
    return _resp(await space_service.update_space(workspace_id, space_id, data.model_dump(exclude_unset=True), user["_id"]))


@router.delete("/{space_id}", status_code=204)
async def delete(workspace_id: str, space_id: str, user: dict = Depends(get_current_user)):
    await space_service.delete_space(workspace_id, space_id, user["_id"])