from typing import Any, Dict, Optional


def build_query(**kwargs: Optional[Any]) -> Dict:
    """Build a MongoDB query dict from keyword args, skipping None values."""
    return {k: v for k, v in kwargs.items() if v is not None}
