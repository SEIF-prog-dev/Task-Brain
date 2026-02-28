from datetime import datetime, timezone
from bson import ObjectId

from app.core.constants import EventType


def new_event(
    workspace_id: str,
    actor_user_id: str,
    type: EventType,
    entity_kind: str,
    entity_id: str,
    data: dict = None,
) -> dict:
    now = datetime.now(timezone.utc)
    return {
        "_id": str(ObjectId()),
        "workspace_id": workspace_id,
        "actor_user_id": actor_user_id,
        "type": type.value,
        "entity": {
            "kind": entity_kind,
            "id": entity_id,
        },
        "data": data or {},
        "created_at": now,
        "is_deleted": False,
    }