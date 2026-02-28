"""
Reusable API-level dependencies.
get_current_user is in core/dependencies.py.
Workspace guards are in services/workspace.py.
"""
from app.core.dependencies import get_current_user  # re-export for convenience

__all__ = ["get_current_user"]
