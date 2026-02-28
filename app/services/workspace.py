from app.core.constants import WorkspaceRole, has_permission
from app.core.exceptions import NotFoundError, ForbiddenError, BadRequestError, ConflictError
from app.models.workspace import new_workspace
from app.models.workspace_member import new_workspace_member
from app.repositories.workspace import workspace_repo
from app.repositories.workspace_member import workspace_member_repo
from app.repositories.user import user_repo


async def require_workspace_role(workspace_id: str, user_id: str, min_role: WorkspaceRole) -> dict:
    ws = await workspace_repo.get_by_id(workspace_id)
    if not ws:
        raise NotFoundError("Workspace")

    member = await workspace_member_repo.get_member(workspace_id, user_id)
    if not member:
        raise ForbiddenError("Not a member of this workspace")

    user_role = WorkspaceRole(member["role"])
    if not has_permission(user_role, min_role):
        raise ForbiddenError(f"Requires '{min_role.value}' role. You have '{user_role.value}'.")
    return member

async def create_workspace(data: dict, user_id: str) -> dict:
    existing = await workspace_repo.get_by_slug(data["slug"])
    if existing:
        raise ConflictError("Slug already taken")

    ws = new_workspace(data["name"], data["slug"], user_id, user_id, data.get("description"))
    await workspace_repo.create(ws)

    member = new_workspace_member(ws["_id"], user_id, WorkspaceRole.OWNER, user_id)
    await workspace_member_repo.create(member)
    return ws


async def list_user_workspaces(user_id: str, skip=0, limit=20) -> list:
    workspace_ids = await workspace_member_repo.get_user_workspaces(user_id)
    if not workspace_ids:
        return []
    return await workspace_repo.get_many({"_id": {"$in": workspace_ids}}, skip, limit)


async def get_workspace(workspace_id: str, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await workspace_repo.get_by_id(workspace_id)


async def update_workspace(workspace_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.ADMIN)
    clean = {k: v for k, v in data.items() if v is not None}
    if not clean:
        raise BadRequestError("No fields to update")
    clean["updated_by"] = user_id
    return await workspace_repo.update(workspace_id, clean)


async def delete_workspace(workspace_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.OWNER)
    await workspace_repo.delete(workspace_id)
    await workspace_member_repo.delete_many({"workspace_id": workspace_id})


async def invite_member(workspace_id: str, data: dict, inviter_id: str) -> dict:
    await require_workspace_role(workspace_id, inviter_id, WorkspaceRole.ADMIN)

    target = await user_repo.get_by_id(data["user_id"])
    if not target:
        raise NotFoundError("User")

    existing = await workspace_member_repo.get_member(workspace_id, data["user_id"])
    if existing:
        raise BadRequestError("User is already a member")

    member = new_workspace_member(workspace_id, data["user_id"], WorkspaceRole(data["role"]), inviter_id)
    await workspace_member_repo.create(member)
    return member


async def remove_member(workspace_id: str, target_user_id: str, remover_id: str):
    await require_workspace_role(workspace_id, remover_id, WorkspaceRole.ADMIN)

    ws = await workspace_repo.get_by_id(workspace_id)
    if ws["owner_user_id"] == target_user_id:
        raise ForbiddenError("Cannot remove workspace owner")

    removed = await workspace_member_repo.remove_member(workspace_id, target_user_id)
    if not removed:
        raise NotFoundError("Member")


async def update_member_role(workspace_id: str, target_user_id: str, role: WorkspaceRole, updater_id: str):
    await require_workspace_role(workspace_id, updater_id, WorkspaceRole.OWNER)

    member = await workspace_member_repo.get_member(workspace_id, target_user_id)
    if not member:
        raise NotFoundError("Member")

    await workspace_member_repo.update(member["_id"], {"role": role.value, "updated_by": updater_id})


async def list_members(workspace_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    members = await workspace_member_repo.get_workspace_members(workspace_id)
    for m in members:
        user = await user_repo.get_by_id(m["user_id"])
        if user:
            m["username"] = user["username"]
            m["email"] = user["email"]
    return members