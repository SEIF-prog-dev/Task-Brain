from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class WorkspaceCreate(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class WorkspaceResponse(BaseModel):
    id: str
    name: str
    slug: Optional[str]
    description: Optional[str] = None
    owner_user_id: str
    plan: Optional[str] = None
    settings: Optional[dict] = {}
    created_at: datetime
    updated_at: datetime