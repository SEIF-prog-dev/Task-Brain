from datetime import datetime
from pydantic import BaseModel


class FavouriteCreate(BaseModel):
    entity_type: str  # "space", "list", "task"
    entity_id: str


class FavouriteResponse(BaseModel):
    id: str
    workspace_id: str
    user_id: str
    entity_type: str
    entity_id: str
    created_at: datetime