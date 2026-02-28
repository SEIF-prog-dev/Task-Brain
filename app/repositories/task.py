from typing import Optional
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository):
    def __init__(self):
        super().__init__("tasks")

    async def get_filtered(self, workspace_id: str, filters: dict, skip=0, limit=50):
        query = {"workspace_id": workspace_id}
        if filters.get("list_id"):
            query["list_id"] = filters["list_id"]
        if filters.get("status"):
            query["status.key"] = filters["status"]
        if filters.get("priority"):
            query["priority"] = filters["priority"]
        if filters.get("assignee_id"):
            query["assignees"] = filters["assignee_id"]
        if filters.get("tag"):
            query["tags"] = filters["tag"]
        return await self.get_many(query, skip, limit, sort=[("position", 1)])

    async def get_subtasks(self, workspace_id: str, parent_task_id: str):
        return await self.get_many({"workspace_id": workspace_id, "parent_task_id": parent_task_id})

    async def increment_subtask_count(self, task_id: str, value: int = 1):
        await self.collection.update_one({"_id": task_id}, {"$inc": {"subtasks_count": value}})
        
    async def search(self, workspace_id: str, query: str, skip=0, limit=20):
        return await self.get_many(
        {"workspace_id": workspace_id, "$text": {"$search": query}},
        skip, limit
    )


task_repo = TaskRepository()