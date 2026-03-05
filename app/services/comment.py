from app.core.constants import WorkspaceRole, EventType, NotificationType
from app.core.database import get_db
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models.comment import new_comment
from app.models.event import new_event
from app.repositories.comment import comment_repo
from app.repositories.task import task_repo
from app.repositories.event import event_repo
from app.services.workspace import require_workspace_role
from app.services.realtime import broadcast_to_workspace
from app.services.notification import send_notification


async def create_comment(workspace_id: str, task_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.MEMBER)

    task = await task_repo.get_by_id(task_id)
    if not task or task["workspace_id"] != workspace_id:
        raise NotFoundError("Task")

    # Only keep mentions that exist in the body
    body = data["body"]
    raw_mentions = data.get("mentions", [])
    valid_mentions = []
    if raw_mentions and body:
        db = get_db()
        for mid in raw_mentions:
            user_doc = await db.users.find_one({"_id": mid, "is_deleted": False})
            username = user_doc.get("username", "")
            if user_doc and (f"@{username}".lower() in body.lower() or mid in body):
                valid_mentions.append(mid)

    comment = new_comment(workspace_id, task_id, user_id, body, valid_mentions)
    await comment_repo.create(comment)

    # Notify mentioned users
    for mentioned_id in comment["mentions"]:
        await send_notification(workspace_id, mentioned_id, NotificationType.MENTION,
                                f"You were mentioned in a comment", user_id, task_id=task_id, comment_id=comment["_id"])

    evt = new_event(workspace_id, user_id, EventType.COMMENT_CREATED, "comment", comment["_id"], {"task_id": task_id})
    await event_repo.create(evt)
    await broadcast_to_workspace(workspace_id, "comment.created", {"comment_id": comment["_id"], "task_id": task_id})

    return comment


async def list_comments(workspace_id: str, task_id: str, user_id: str, skip=0, limit=50) -> list:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.GUEST)
    return await comment_repo.get_by_task(workspace_id, task_id, skip, limit)


async def update_comment(workspace_id: str, comment_id: str, data: dict, user_id: str) -> dict:
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.MEMBER)
    comment = await comment_repo.get_by_id(comment_id)
    if not comment or comment["workspace_id"] != workspace_id:
        raise NotFoundError("Comment")
    if comment["author_user_id"] != user_id:
        raise ForbiddenError("You can only edit your own comments")

    # Revalidate mentions against new body
    body = data["body"]
    old_mentions = comment.get("mentions", [])
    valid_mentions = []
    if old_mentions and body:
        db = get_db()
        for mid in old_mentions:
            user_doc = await db.users.find_one({"_id": mid, "is_deleted": False})
            if user_doc:
                username = user_doc.get("username", "")
                if f"@{username}".lower() in body.lower() or mid in body:
                    valid_mentions.append(mid)

    return await comment_repo.update(comment_id, {"body": body, "mentions": valid_mentions, "updated_by": user_id})


async def delete_comment(workspace_id: str, comment_id: str, user_id: str):
    await require_workspace_role(workspace_id, user_id, WorkspaceRole.MEMBER)
    comment = await comment_repo.get_by_id(comment_id)
    if not comment or comment["workspace_id"] != workspace_id:
        raise NotFoundError("Comment")
    if comment["author_user_id"] != user_id:
        raise ForbiddenError("You can only delete your own comments")
    await comment_repo.delete(comment_id)