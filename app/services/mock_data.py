from datetime import datetime, timezone, timedelta

from app.core.security import hash_password
from app.core.constants import WorkspaceRole, NotificationType
from app.models.user import new_user
from app.models.workspace import new_workspace
from app.models.workspace_member import new_workspace_member
from app.models.space import new_space
from app.models.list import new_list
from app.models.task import new_task
from app.models.comment import new_comment
from app.repositories.user import user_repo
from app.repositories.workspace import workspace_repo
from app.repositories.workspace_member import workspace_member_repo
from app.repositories.space import space_repo
from app.repositories.list import list_repo
from app.repositories.task import task_repo
from app.repositories.comment import comment_repo


async def generate_mock_data() -> dict:
    # Users
    alice = new_user("alice@test.com", "Alice", hash_password("pass123"))
    bob = new_user("bob@test.com", "Bob", hash_password("pass123"))
    charlie = new_user("charlie@test.com", "Charlie", hash_password("pass123"))

    for u in [alice, bob, charlie]:
        if not await user_repo.get_by_email(u["email"]):
            await user_repo.create(u)

    # Workspace
    ws = new_workspace("Acme Project", "acme-project", alice["_id"], alice["_id"])
    await workspace_repo.create(ws)

    # Members
    for uid, role in [(alice["_id"], WorkspaceRole.OWNER), (bob["_id"], WorkspaceRole.ADMIN), (charlie["_id"], WorkspaceRole.MEMBER)]:
        m = new_workspace_member(ws["_id"], uid, role, alice["_id"])
        await workspace_member_repo.create(m)

    # Space
    space = new_space(ws["_id"], "Backend", alice["_id"], "Backend dev", "#10b981")
    await space_repo.create(space)

    # Lists
    todo = new_list(ws["_id"], space["_id"], "To Do", alice["_id"])
    doing = new_list(ws["_id"], space["_id"], "Doing", alice["_id"], order=2000)
    done = new_list(ws["_id"], space["_id"], "Done", alice["_id"], order=3000)
    for l in [todo, doing, done]:
        await list_repo.create(l)

    # Tasks
    tasks = [
        ("Setup CI/CD", todo["_id"], "URGENT", [bob["_id"]], "TODO"),
        ("Design API", doing["_id"], "HIGH", [alice["_id"]], "DOING"),
        ("Write tests", todo["_id"], "MEDIUM", [charlie["_id"]], "TODO"),
        ("Deploy staging", done["_id"], "HIGH", [bob["_id"]], "DONE"),
    ]
    for title, lid, pri, assignees, status_key in tasks:
        t = new_task(ws["_id"], space["_id"], lid, title, alice["_id"], priority=pri, assignees=assignees)
        t["status"] = {"key": status_key, "label": status_key.replace("_", " ").title()}
        await task_repo.create(t)

        # Add a comment
        c = new_comment(ws["_id"], t["_id"], bob["_id"], f"Working on: {title}")
        await comment_repo.create(c)

    return {
        "users": 3,
        "workspaces": 1,
        "spaces": 1,
        "lists": 3,
        "tasks": len(tasks),
        "comments": len(tasks),
        "credentials": {"email": "alice@test.com", "password": "pass123"},
    }