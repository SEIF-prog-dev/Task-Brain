from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class SpaceCreate(BaseModel):
    name: str
    description: Optional[str] = None
    color: Optional[str] = None
    order: Optional[int] = 1000


class SpaceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    color: Optional[str] = None
    order: Optional[int] = None


class SpaceResponse(BaseModel):
    id: str
    name: str
    workspace_id: str
    description: Optional[str] = None
    color: Optional[str] = None
    order: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None