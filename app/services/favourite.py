from datetime import datetime, timezone

from app.core.constants import WorkspaceRole
from app.core.database import get_db
from app.core.exceptions import NotFoundError, BadRequestError
from app.models.favourite import new_favourite
from app.repositories.favourite import favourite_repo
from app.services.workspace import require_workspace_role


async def add_favourite(workspace_id: str, entity_type: str, entity_id: str, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)

    if entity_type not in ("space", "list", "task"):
        raise BadRequestError("entity_type must be space, list, or task")

    # Check if active favourite exists
    existing = await favourite_repo.find_favourite(workspace_id, user_id, entity_type, entity_id)
    if existing:
        raise BadRequestError("Already in favourites")

    # Check if soft-deleted favourite exists → restore it
    db = get_db()
    deleted = await db.favourites.find_one({
        "workspace_id": workspace_id,
        "user_id": user_id,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "is_deleted": True
    })
    if deleted:
        await db.favourites.update_one(
            {"_id": deleted["_id"]},
            {"$set": {"is_deleted": False, "updated_at": datetime.now(timezone.utc)}}
        )
        deleted["is_deleted"] = False
        return deleted

    # Create new
    fav = new_favourite(workspace_id, user_id, entity_type, entity_id)
    await favourite_repo.create(fav)
    return fav


async def remove_favourite(workspace_id: str, favourite_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    fav = await favourite_repo.get_by_id(favourite_id)
    if not fav or fav["workspace_id"] != workspace_id or fav["user_id"] != user_id:
        raise NotFoundError("Favourite")
    await favourite_repo.delete(favourite_id)


async def list_favourites(workspace_id: str, user_id: str, entity_type: str = None) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await favourite_repo.get_user_favourites(workspace_id, user_id, entity_type)