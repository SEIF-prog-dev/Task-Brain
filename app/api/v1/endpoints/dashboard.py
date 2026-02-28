from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.services import dashboard as dashboard_service

router = APIRouter()


@router.get("/")
async def get_stats(workspace_id: str, user: dict = Depends(get_current_user)):
    return await dashboard_service.get_workspace_stats(workspace_id, user["_id"])