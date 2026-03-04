from typing import List

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.list import ListCreate, ListUpdate, ListResponse
from app.services import list as list_service

router = APIRouter()


def _resp(l: dict) -> dict:
    return {
        "id": l["_id"], "name": l["name"], "workspace_id": l["workspace_id"],
        "space_id": l["space_id"], "description": l.get("description"),
        "statuses": l.get("statuses", []), "order": l.get("order", 0),
        "created_at": l["created_at"], "updated_at": l["updated_at"],
        "created_by": l.get("created_by"), "updated_by": l.get("updated_by"),
    }


@router.post("/", response_model=ListResponse, status_code=201)
async def create(workspace_id: str, data: ListCreate, user: dict = Depends(get_current_user)):
    lst = await list_service.create_list(workspace_id, data.model_dump(), user["_id"])
    return _resp(lst)


@router.get("/", response_model=List[ListResponse])
async def list_all(
    workspace_id: str,
    space_id: str = Query(None),
    skip: int = Query(0),
    limit: int = Query(20),
    user: dict = Depends(get_current_user),
):
    items = await list_service.list_lists(workspace_id, user["_id"], space_id, skip, limit)
    return [_resp(l) for l in items]

@router.get("/paginated")
async def list_paginated(
    workspace_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    space_id: str = Query(None),
    user: dict = Depends(get_current_user),
):
    result = await list_service.list_lists_paginated(workspace_id, user["_id"], page, page_size, space_id)
    result["data"] = [_resp(l) for l in result["data"]]
    return result


@router.get("/{list_id}", response_model=ListResponse)
async def get_one(workspace_id: str, list_id: str, user: dict = Depends(get_current_user)):
    return _resp(await list_service.get_list(workspace_id, list_id, user["_id"]))


@router.patch("/{list_id}", response_model=ListResponse)
async def update(workspace_id: str, list_id: str, data: ListUpdate, user: dict = Depends(get_current_user)):
    return _resp(await list_service.update_list(workspace_id, list_id, data.model_dump(exclude_unset=True), user["_id"]))


@router.delete("/{list_id}", status_code=204)
async def delete(workspace_id: str, list_id: str, user: dict = Depends(get_current_user)):
    await list_service.delete_list(workspace_id, list_id, user["_id"])