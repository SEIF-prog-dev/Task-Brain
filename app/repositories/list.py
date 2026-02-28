from app.repositories.base import BaseRepository


class ListRepository(BaseRepository):
    def __init__(self):
        super().__init__("lists")

    async def get_by_workspace(self, workspace_id: str, space_id: str = None, skip=0, limit=20):
        query = {"workspace_id": workspace_id}
        if space_id:
            query["space_id"] = space_id
        return await self.get_many(query, skip, limit, sort=[("order", 1)])


list_repo = ListRepository()