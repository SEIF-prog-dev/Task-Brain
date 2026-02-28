from app.repositories.base import BaseRepository


class CommentRepository(BaseRepository):
    def __init__(self):
        super().__init__("comments")

    async def get_by_task(self, workspace_id: str, task_id: str, skip=0, limit=50):
        return await self.get_many(
            {"workspace_id": workspace_id, "task_id": task_id},
            skip, limit, sort=[("created_at", 1)]
        )


comment_repo = CommentRepository()