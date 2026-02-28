from app.repositories.base import BaseRepository


class FavouriteRepository(BaseRepository):
    def __init__(self):
        super().__init__("favourites")

    async def get_user_favourites(self, workspace_id: str, user_id: str, entity_type: str = None):
        query = {"workspace_id": workspace_id, "user_id": user_id}
        if entity_type:
            query["entity_type"] = entity_type
        return await self.get_many(query, limit=100, sort=[("created_at", -1)])

    async def find_favourite(self, workspace_id: str, user_id: str, entity_type: str, entity_id: str):
        return await self.find_one({
            "workspace_id": workspace_id, "user_id": user_id,
            "entity_type": entity_type, "entity_id": entity_id,
        })


favourite_repo = FavouriteRepository()