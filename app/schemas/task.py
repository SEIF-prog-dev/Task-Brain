from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel


class TaskCreate(BaseModel):
    list_id: str
    space_id: str
    title: str
    description: Optional[str] = None
    priority: Optional[str] = None
    assignees: Optional[List[str]] = []
    tags: Optional[List[str]] = []
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    position: Optional[int] = 1000


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    assignees: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    list_id: Optional[str] = None
    position: Optional[int] = None


class TaskStatusUpdate(BaseModel):
    status: Dict[str, str]  # {"key": "DOING", "label": "Doing"}


class TaskResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    workspace_id: str
    space_id: str
    list_id: str
    status: Dict[str, str]
    priority: Optional[str] = None
    assignees: List[str] = []
    tags: List[str] = []
    due_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    position: int = 0
    parent_task_id: Optional[str] = None
    subtasks_count: int = 0
    created_at: datetime
    updated_at: datetime
    created_by: Optional[str] = None
    updated_by: Optional[str] = None