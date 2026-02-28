from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from app.core.security import decode_token
from app.core.database import get_db
from app.services.realtime import manager

router = APIRouter()


async def _verify_ws_token(token: str) -> dict | None:
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        return None
    db = get_db()
    return await db.users.find_one({"_id": payload["sub"]})


@router.websocket("/ws/{workspace_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    workspace_id: str,
    token: str = Query(...),
):
    user = await _verify_ws_token(token)
    if not user:
        await websocket.close(code=4001, reason="Invalid token")
        return

    db = get_db()
    member = await db.workspace_members.find_one(
        {"workspace_id": workspace_id, "user_id": user["_id"], "is_deleted": False}
    )
    if not member:
        await websocket.close(code=4003, reason="Not a workspace member")
        return

    await manager.connect(websocket, workspace_id, user["_id"])

    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, workspace_id)