from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    id: str
    workspace_id: str
    owner_user_id: str
    type: str
    title: str
    payload: dict = {}
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime