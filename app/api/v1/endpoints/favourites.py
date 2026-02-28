from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user
from app.schemas.favourite import FavouriteCreate, FavouriteResponse
from app.services import favourite as fav_service

router = APIRouter()


def _resp(f: dict) -> dict:
    return {
        "id": f["_id"], "workspace_id": f["workspace_id"],
        "user_id": f["user_id"], "entity_type": f["entity_type"],
        "entity_id": f["entity_id"], "created_at": f["created_at"],
    }


@router.post("/", response_model=FavouriteResponse, status_code=201)
async def add(workspace_id: str, data: FavouriteCreate, user: dict = Depends(get_current_user)):
    fav = await fav_service.add_favourite(workspace_id, data.entity_type, data.entity_id, user["_id"])
    return _resp(fav)


@router.get("/", response_model=List[FavouriteResponse])
async def list_all(workspace_id: str, entity_type: Optional[str] = Query(None), user: dict = Depends(get_current_user)):
    items = await fav_service.list_favourites(workspace_id, user["_id"], entity_type)
    return [_resp(f) for f in items]


@router.delete("/{favourite_id}", status_code=204)
async def remove(workspace_id: str, favourite_id: str, user: dict = Depends(get_current_user)):
    await fav_service.remove_favourite(workspace_id, favourite_id, user["_id"])