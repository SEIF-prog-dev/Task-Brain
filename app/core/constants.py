from enum import Enum


class WorkspaceRole(str, Enum):
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"
    GUEST = "GUEST"


ROLE_HIERARCHY = {
    WorkspaceRole.GUEST: 0,
    WorkspaceRole.MEMBER: 1,
    WorkspaceRole.ADMIN: 2,
    WorkspaceRole.OWNER: 3,
}


def has_permission(user_role: WorkspaceRole, required_role: WorkspaceRole) -> bool:
    return ROLE_HIERARCHY.get(user_role, -1) >= ROLE_HIERARCHY.get(required_role, 999)


class MemberStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INVITED = "INVITED"
    SUSPENDED = "SUSPENDED"


class TaskPriority(str, Enum):
    URGENT = "URGENT"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class NotificationType(str, Enum):
    ASSIGNED = "ASSIGNED"
    MENTION = "MENTION"
    STATUS_CHANGED = "STATUS_CHANGED"
    COMMENTED = "COMMENTED"


class EventType(str, Enum):
    TASK_CREATED = "task.created"
    TASK_UPDATED = "task.updated"
    TASK_DELETED = "task.deleted"
    TASK_STATUS_CHANGED = "task.status_changed"
    COMMENT_CREATED = "comment.created"
    NOTIFICATION_CREATED = "notification.created"
    MEMBER_ADDED = "member.added"
    MEMBER_REMOVED = "member.removed"