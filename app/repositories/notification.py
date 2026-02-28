from datetime import datetime, timezone
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository):
    def __init__(self):
        super().__init__("notifications")

    async def get_user_notifications(self, workspace_id: str, user_id: str, unread_only=False, skip=0, limit=20):
        query = {"workspace_id": workspace_id, "owner_user_id": user_id}
        if unread_only:
            query["is_read"] = False
        return await self.get_many(query, skip, limit, sort=[("created_at", -1)])

    async def mark_as_read(self, notif_id: str):
        now = datetime.now(timezone.utc)
        await self.collection.update_one(
            {"_id": notif_id, "is_deleted": False},
            {"$set": {"is_read": True, "read_at": now, "updated_at": now}}
        )

    async def mark_all_as_read(self, workspace_id: str, user_id: str) -> int:
        now = datetime.now(timezone.utc)
        result = await self.collection.update_many(
            {"workspace_id": workspace_id, "owner_user_id": user_id, "is_read": False, "is_deleted": False},
            {"$set": {"is_read": True, "read_at": now, "updated_at": now}}
        )
        return result.modified_count


notification_repo = NotificationRepository()