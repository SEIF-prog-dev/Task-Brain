import asyncio
import uuid
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.core.database import connect_db, close_db, get_db


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def client() -> AsyncGenerator:
    await connect_db()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    # Clean up
    db = get_db()
    for col in ["users", "workspaces", "workspace_members", "spaces", "sprints",
                 "lists", "tasks", "comments", "notifications", "events"]:
        await db[col].delete_many({})
    await close_db()


@pytest_asyncio.fixture
async def auth_headers(client: AsyncClient) -> dict:
    """Register a fresh user and return Bearer headers."""
    email = f"test-{uuid.uuid4().hex[:8]}@test.com"
    res = await client.post("/api/v1/auth/register", json={
        "email": email,
        "username": "testuser",
        "password": "Test1234!",
    })
    assert res.status_code == 200
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def workspace_id(client: AsyncClient, auth_headers: dict) -> str:
    """Create a workspace and return its id."""
    res = await client.post("/api/v1/workspaces/", json={
        "name": "Test Workspace",
        "description": "For testing",
    }, headers=auth_headers)
    assert res.status_code == 201
    return res.json()["id"]
