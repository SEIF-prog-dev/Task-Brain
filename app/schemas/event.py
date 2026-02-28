from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class EventResponse(BaseModel):
    id: str
    workspace_id: str
    actor_user_id: str
    type: str
    entity: dict = {}
    data: dict = {}
    created_at: datetime