import json
from typing import Dict, List
from datetime import datetime, timezone

from fastapi import WebSocket


class ConnectionManager:
    """Manages WebSocket connections grouped by workspace rooms."""

    def __init__(self):
        self.rooms: Dict[str, List[dict]] = {}

    async def connect(self, websocket: WebSocket, workspace_id: str, user_id: str):
        await websocket.accept()
        if workspace_id not in self.rooms:
            self.rooms[workspace_id] = []
        self.rooms[workspace_id].append({"ws": websocket, "user_id": user_id})

    def disconnect(self, websocket: WebSocket, workspace_id: str):
        if workspace_id in self.rooms:
            self.rooms[workspace_id] = [
                c for c in self.rooms[workspace_id] if c["ws"] != websocket
            ]
            if not self.rooms[workspace_id]:
                del self.rooms[workspace_id]

    async def broadcast_to_room(self, workspace_id: str, event: dict):
        if workspace_id not in self.rooms:
            return
        dead = []
        for conn in self.rooms[workspace_id]:
            try:
                await conn["ws"].send_text(json.dumps(event, default=str))
            except Exception:
                dead.append(conn)
        for d in dead:
            self.rooms[workspace_id].remove(d)

    async def send_to_user(self, workspace_id: str, user_id: str, event: dict):
        if workspace_id not in self.rooms:
            return
        for conn in self.rooms[workspace_id]:
            if conn["user_id"] == user_id:
                try:
                    await conn["ws"].send_text(json.dumps(event, default=str))
                except Exception:
                    pass


# Singleton
manager = ConnectionManager()


async def broadcast_to_workspace(workspace_id: str, event_type: str, data: dict):
    """Helper used by services to broadcast events."""
    event = {
        "event": event_type,
        "data": data,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    await manager.broadcast_to_room(workspace_id, event)
