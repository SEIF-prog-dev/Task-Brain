from app.repositories.base import BaseRepository


class WorkspaceRepository(BaseRepository):
    def __init__(self):
        super().__init__("workspaces")

    async def get_by_owner(self, owner_id: str, skip=0, limit=20):
        return await self.get_many({"owner_user_id": owner_id}, skip, limit)

    async def get_by_slug(self, slug: str):
        return await self.find_one({"slug": slug})


workspace_repo = WorkspaceRepository()