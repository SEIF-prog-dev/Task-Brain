from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.core.constants import WorkspaceRole


class MemberInvite(BaseModel):
    user_id: str
    role: WorkspaceRole = WorkspaceRole.MEMBER


class MemberUpdateRole(BaseModel):
    role: WorkspaceRole


class MemberResponse(BaseModel):
    id: str
    workspace_id: str
    user_id: str
    role: str
    status: Optional[str] = None
    joined_at: Optional[datetime] = None
    username: Optional[str] = None
    email: Optional[str] = None