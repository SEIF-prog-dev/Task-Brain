from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class PaginationParams(BaseModel):
    skip: int = 0
    limit: int = 20


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    skip: int
    limit: int


class MessageResponse(BaseModel):
    message: str
