from datetime import datetime, timezone
from bson import ObjectId

from app.core.constants import WorkspaceRole, MemberStatus


def new_workspace_member(
    workspace_id: str,
    user_id: str,
    role: WorkspaceRole = WorkspaceRole.MEMBER,
    created_by: str = None,
    invited_email: str = None,
    invited_by: str = None,
) -> dict:
    now = datetime.now(timezone.utc)
    is_active = invited_email is None
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "user_id": user_id,
        "role": role.value,
        "status": MemberStatus.ACTIVE.value if is_active else MemberStatus.INVITED.value,
        "invited_email": invited_email,
        "invited_by": invited_by,
        "joined_at": now if is_active else None,
        "created_at": now,
        "updated_at": now,
        "created_by": created_by or user_id,
        "updated_by": created_by or user_id,
        "is_deleted": False,
    }