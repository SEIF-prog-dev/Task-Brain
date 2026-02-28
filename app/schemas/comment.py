from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class CommentCreate(BaseModel):
    body: str
    mentions: Optional[List[str]] = []


class CommentUpdate(BaseModel):
    body: str


class CommentResponse(BaseModel):
    id: str
    workspace_id: str
    task_id: str
    author_user_id: str
    body: str
    mentions: List[str] = []
    attachments: List[dict] = []
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None