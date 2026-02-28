from app.core.constants import NotificationType
from app.core.exceptions import NotFoundError
from app.models.notification import new_notification
from app.repositories.notification import notification_repo
from app.services.realtime import broadcast_to_workspace


async def send_notification(
    workspace_id: str,
    owner_user_id: str,
    type: NotificationType,
    title: str,
    created_by: str,
    task_id: str = None,
    comment_id: str = None,
    status_key: str = None,
):
    notif = new_notification(
        workspace_id, owner_user_id, type, title, created_by,
        task_id=task_id, comment_id=comment_id,
        from_user_id=created_by, status_key=status_key,
    )
    await notification_repo.create(notif)
    await broadcast_to_workspace(workspace_id, "notification.created", {"notification_id": notif["_id"], "user_id": owner_user_id})
    return notif


async def get_user_notifications(workspace_id: str, user_id: str, unread_only=False, skip=0, limit=20):
    return await notification_repo.get_user_notifications(workspace_id, user_id, unread_only, skip, limit)


async def mark_as_read(workspace_id: str, notif_id: str, user_id: str):
    notif = await notification_repo.get_by_id(notif_id)
    if not notif or notif["workspace_id"] != workspace_id or notif["owner_user_id"] != user_id:
        raise NotFoundError("Notification")
    await notification_repo.mark_as_read(notif_id)


async def mark_all_as_read(workspace_id: str, user_id: str) -> int:
    return await notification_repo.mark_all_as_read(workspace_id, user_id)