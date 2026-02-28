from app.repositories.base import BaseRepository


class SpaceRepository(BaseRepository):
    def __init__(self):
        super().__init__("spaces")

    async def get_by_workspace(self, workspace_id: str, skip=0, limit=20):
        return await self.get_many({"workspace_id": workspace_id}, skip, limit, sort=[("order", 1)])


space_repo = SpaceRepository()