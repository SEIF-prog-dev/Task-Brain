from app.core.constants import WorkspaceRole
from app.core.exceptions import NotFoundError, BadRequestError
from app.models.space import new_space
from app.repositories.space import space_repo
from app.services.workspace import require_workspace_role
from app.services.realtime import broadcast_to_workspace



async def create_space(workspace_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    space = new_space(workspace_id, data["name"], user_id, data.get("description"), data.get("color"), data.get("order", 1000))
    await space_repo.create(space)
    await broadcast_to_workspace(workspace_id, "space.created", {"space_id": space["_id"], "name": space["name"]})
    return space


async def list_spaces(workspace_id: str, user_id: str, skip=0, limit=20) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await space_repo.get_by_workspace(workspace_id, skip, limit)


async def get_space(workspace_id: str, space_id: str, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    space = await space_repo.get_by_id(space_id)
    if not space or space["workspace_id"] != workspace_id:
        raise NotFoundError("Space")
    return space


async def update_space(workspace_id: str, space_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    space = await space_repo.get_by_id(space_id)
    if not space or space["workspace_id"] != workspace_id:
        raise NotFoundError("Space")
    clean = {k: v for k, v in data.items() if v is not None}
    if not clean:
        raise BadRequestError("No fields to update")
    clean["updated_by"] = user_id
    return await space_repo.update(space_id, clean)


async def delete_space(workspace_id: str, space_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    space = await space_repo.get_by_id(space_id)
    if not space or space["workspace_id"] != workspace_id:
        raise NotFoundError("Space")
    await space_repo.delete(space_id)

async def list_spaces_paginated(workspace_id: str, user_id: str, page: int = 1, page_size: int = 10) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await space_repo.get_paginated({"workspace_id": workspace_id}, page, page_size, sort=[("order", 1)])