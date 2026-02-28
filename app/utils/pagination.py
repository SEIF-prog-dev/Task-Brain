from fastapi import Query


def pagination_params(
    skip: int = Query(0, ge=0, description="Items to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max items"),
) -> dict:
    return {"skip": skip, "limit": limit}
