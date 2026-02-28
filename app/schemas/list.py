from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class StatusDef(BaseModel):
    key: str
    label: str
    order: int = 0


class ListCreate(BaseModel):
    name: str
    space_id: str
    description: Optional[str] = None
    statuses: Optional[List[StatusDef]] = None
    order: Optional[int] = 1000


class ListUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    statuses: Optional[List[StatusDef]] = None
    order: Optional[int] = None


class ListResponse(BaseModel):
    id: str
    name: str
    workspace_id: str
    space_id: str
    description: Optional[str] = None
    statuses: List[StatusDef] = []
    order: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None