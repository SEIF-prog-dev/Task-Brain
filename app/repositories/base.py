from typing import List, Optional
from datetime import datetime, timezone

from app.core.database import get_db


class BaseRepository:
    def __init__(self, collection_name: str):
        self.collection_name = collection_name

    @property
    def collection(self):
        return get_db()[self.collection_name]

    def _base_filter(self, filter: dict = None) -> dict:
        """Always inject is_deleted=False."""
        f = {"is_deleted": False}
        if filter:
            f.update(filter)
        return f

    async def create(self, document: dict) -> dict:
        await self.collection.insert_one(document)
        return document

    async def get_by_id(self, id: str) -> Optional[dict]:
        return await self.collection.find_one(self._base_filter({"_id": id}))

    async def get_many(self, filter: dict = None, skip: int = 0, limit: int = 20, sort: list = None) -> List[dict]:
        cursor = self.collection.find(self._base_filter(filter))
        if sort:
            cursor = cursor.sort(sort)
        return await cursor.skip(skip).limit(limit).to_list(length=limit)

    async def count(self, filter: dict = None) -> int:
        return await self.collection.count_documents(self._base_filter(filter))

    async def get_paginated(self, filter: dict = None, page: int = 1, page_size: int = 10, sort: list = None) -> dict:
        total = await self.count(filter)
        total_pages = max(1, (total + page_size - 1) // page_size)
        page = max(1, min(page, total_pages))
        skip = (page - 1) * page_size

        cursor = self.collection.find(self._base_filter(filter))
        if sort:
            cursor = cursor.sort(sort)
        data = await cursor.skip(skip).limit(page_size).to_list(length=page_size)

        return {
            "data": data,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    async def update(self, id: str, data: dict) -> Optional[dict]:
        data["updated_at"] = datetime.now(timezone.utc)
        await self.collection.update_one({"_id": id, "is_deleted": False}, {"$set": data})
        return await self.get_by_id(id)

    async def delete(self, id: str) -> bool:
        """Soft delete."""
        now = datetime.now(timezone.utc)
        result = await self.collection.update_one(
            {"_id": id, "is_deleted": False},
            {"$set": {"is_deleted": True, "deleted_at": now, "updated_at": now}}
        )
        return result.modified_count > 0

    async def hard_delete(self, id: str) -> bool:
        """Real delete (DEV only)."""
        result = await self.collection.delete_one({"_id": id})
        return result.deleted_count > 0

    async def delete_many(self, filter: dict) -> int:
        """Soft delete many."""
        now = datetime.now(timezone.utc)
        result = await self.collection.update_many(
            self._base_filter(filter),
            {"$set": {"is_deleted": True, "deleted_at": now, "updated_at": now}}
        )
        return result.modified_count

    async def find_one(self, filter: dict) -> Optional[dict]:
        return await self.collection.find_one(self._base_filter(filter))

    async def exists(self, filter: dict) -> bool:
        return await self.count(filter) > 0