from app.core.constants import WorkspaceRole
from app.core.exceptions import NotFoundError, BadRequestError
from app.models.list import new_list
from app.repositories.list import list_repo
from app.repositories.space import space_repo
from app.services.workspace import require_workspace_role


async def create_list(workspace_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)

    space = await space_repo.get_by_id(data["space_id"])
    if not space or space["workspace_id"] != workspace_id:
        raise NotFoundError("Space")

    lst = new_list(workspace_id, data["space_id"], data["name"], user_id, data.get("description"), data.get("statuses"), data.get("order", 1000))
    await list_repo.create(lst)
    return lst


async def list_lists(workspace_id: str, user_id: str, space_id: str = None, skip=0, limit=20) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await list_repo.get_by_workspace(workspace_id, space_id, skip, limit)


async def get_list(workspace_id: str, list_id: str, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    lst = await list_repo.get_by_id(list_id)
    if not lst or lst["workspace_id"] != workspace_id:
        raise NotFoundError("List")
    return lst


async def update_list(workspace_id: str, list_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    lst = await list_repo.get_by_id(list_id)
    if not lst or lst["workspace_id"] != workspace_id:
        raise NotFoundError("List")
    clean = {k: v for k, v in data.items() if v is not None}
    if not clean:
        raise BadRequestError("No fields to update")
    clean["updated_by"] = user_id
    return await list_repo.update(list_id, clean)


async def delete_list(workspace_id: str, list_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    lst = await list_repo.get_by_id(list_id)
    if not lst or lst["workspace_id"] != workspace_id:
        raise NotFoundError("List")
    await list_repo.delete(list_id)


async def list_lists_paginated(workspace_id: str, user_id: str, page: int = 1, page_size: int = 10, space_id: str = None) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    query = {"workspace_id": workspace_id}
    if space_id:
        query["space_id"] = space_id
    return await list_repo.get_paginated(query, page, page_size, sort=[("order", 1)])