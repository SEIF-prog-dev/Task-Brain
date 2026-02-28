from app.repositories.base import BaseRepository


class EventRepository(BaseRepository):
    def __init__(self):
        super().__init__("events")

    async def get_by_workspace(self, workspace_id: str, skip=0, limit=50):
        return await self.get_many(
            {"workspace_id": workspace_id}, skip, limit, sort=[("created_at", -1)]
        )
    async def get_by_entity(self, entity_kind: str, entity_id: str, skip=0, limit=20):
        return await self.get_many(
        {"entity.kind": entity_kind, "entity.id": entity_id},
        skip, limit, sort=[("created_at", -1)]
    )


event_repo = EventRepository()