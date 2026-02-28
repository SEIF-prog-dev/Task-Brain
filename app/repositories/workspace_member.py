from app.repositories.base import BaseRepository


class WorkspaceMemberRepository(BaseRepository):
    def __init__(self):
        super().__init__("workspace_members")

    async def get_member(self, workspace_id: str, user_id: str):
        return await self.find_one({"workspace_id": workspace_id, "user_id": user_id, "status": "ACTIVE"})

    async def get_workspace_members(self, workspace_id: str, skip=0, limit=50):
        return await self.get_many({"workspace_id": workspace_id}, skip, limit)

    async def get_user_workspaces(self, user_id: str):
        members = await self.get_many({"user_id": user_id, "status": "ACTIVE"}, limit=100)
        return [m["workspace_id"] for m in members]

    async def remove_member(self, workspace_id: str, user_id: str) -> bool:
        return await self.delete_by_filter({"workspace_id": workspace_id, "user_id": user_id})

    async def delete_by_filter(self, filter: dict) -> bool:
        """Soft delete by custom filter."""
        from datetime import datetime, timezone
        now = datetime.now(timezone.utc)
        result = await self.collection.update_one(
            self._base_filter(filter),
            {"$set": {"is_deleted": True, "deleted_at": now, "updated_at": now}}
        )
        return result.modified_count > 0


workspace_member_repo = WorkspaceMemberRepository()