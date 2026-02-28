from fastapi import APIRouter

from app.api.v1.endpoints import auth, workspaces, spaces, lists, tasks, comments, notifications, websocket, dev, favourites , dashboard


api_v1_router = APIRouter()

api_v1_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_v1_router.include_router(workspaces.router, prefix="/workspaces", tags=["Workspaces"])
api_v1_router.include_router(spaces.router, prefix="/workspaces/{workspace_id}/spaces", tags=["Spaces"])
api_v1_router.include_router(lists.router, prefix="/workspaces/{workspace_id}/lists", tags=["Lists"])
api_v1_router.include_router(tasks.router, prefix="/workspaces/{workspace_id}/tasks", tags=["Tasks"])
api_v1_router.include_router(comments.router, prefix="/workspaces/{workspace_id}/tasks/{task_id}/comments", tags=["Comments"])
api_v1_router.include_router(notifications.router, prefix="/workspaces/{workspace_id}/notifications", tags=["Notifications"])
api_v1_router.include_router(websocket.router, tags=["WebSocket"])
api_v1_router.include_router(favourites.router, prefix="/workspaces/{workspace_id}/favourites", tags=["Favourites"])
from app.api.v1.endpoints import auth, workspaces, spaces, lists, tasks, comments, notifications, websocket, dev, favourites, dashboard
api_v1_router.include_router(dashboard.router, prefix="/workspaces/{workspace_id}/dashboard", tags=["Dashboard"])
api_v1_router.include_router(dev.router, prefix="/dev", tags=["Dev"])
