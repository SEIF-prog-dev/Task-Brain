import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_workspace(client: AsyncClient, auth_headers: dict):
    res = await client.post("/api/v1/workspaces/", json={
        "name": "Project Alpha", "description": "Main project",
    }, headers=auth_headers)
    assert res.status_code == 201
    assert res.json()["name"] == "Project Alpha"


@pytest.mark.asyncio
async def test_list_workspaces(client: AsyncClient, auth_headers: dict):
    res = await client.get("/api/v1/workspaces/", headers=auth_headers)
    assert res.status_code == 200
    assert isinstance(res.json(), list)


@pytest.mark.asyncio
async def test_get_workspace(client: AsyncClient, auth_headers: dict, workspace_id: str):
    res = await client.get(f"/api/v1/workspaces/{workspace_id}", headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["id"] == workspace_id


@pytest.mark.asyncio
async def test_update_workspace(client: AsyncClient, auth_headers: dict, workspace_id: str):
    res = await client.patch(f"/api/v1/workspaces/{workspace_id}", json={
        "name": "Updated Name",
    }, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Updated Name"


@pytest.mark.asyncio
async def test_list_members(client: AsyncClient, auth_headers: dict, workspace_id: str):
    res = await client.get(f"/api/v1/workspaces/{workspace_id}/members", headers=auth_headers)
    assert res.status_code == 200
    assert len(res.json()) >= 1  # owner is auto-added
