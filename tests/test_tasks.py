import pytest
from httpx import AsyncClient


async def _create_space_sprint_list(client: AsyncClient, auth_headers: dict, workspace_id: str) -> dict:
    """Helper: create space → sprint → list, return IDs."""
    space = await client.post(f"/api/v1/workspaces/{workspace_id}/spaces", json={
        "name": "Dev Space",
    }, headers=auth_headers)
    space_id = space.json()["id"]

    sprint = await client.post(f"/api/v1/spaces/{space_id}/sprints", json={
        "name": "Sprint 1",
    }, headers=auth_headers)
    sprint_id = sprint.json()["id"]

    lst = await client.post(f"/api/v1/spaces/{space_id}/lists", json={
        "name": "To Do", "sprint_id": sprint_id,
    }, headers=auth_headers)
    list_id = lst.json()["id"]

    return {"space_id": space_id, "sprint_id": sprint_id, "list_id": list_id}


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient, auth_headers: dict, workspace_id: str):
    ids = await _create_space_sprint_list(client, auth_headers, workspace_id)
    res = await client.post(f"/api/v1/lists/{ids['list_id']}/tasks", json={
        "title": "Build API", "priority": "high",
    }, headers=auth_headers)
    assert res.status_code == 201
    assert res.json()["title"] == "Build API"
    assert res.json()["status"] == "todo"


@pytest.mark.asyncio
async def test_list_tasks(client: AsyncClient, auth_headers: dict, workspace_id: str):
    ids = await _create_space_sprint_list(client, auth_headers, workspace_id)
    await client.post(f"/api/v1/lists/{ids['list_id']}/tasks", json={"title": "Task A"}, headers=auth_headers)
    await client.post(f"/api/v1/lists/{ids['list_id']}/tasks", json={"title": "Task B"}, headers=auth_headers)

    res = await client.get(f"/api/v1/lists/{ids['list_id']}/tasks", headers=auth_headers)
    assert res.status_code == 200
    assert len(res.json()) >= 2


@pytest.mark.asyncio
async def test_filter_tasks_by_status(client: AsyncClient, auth_headers: dict, workspace_id: str):
    ids = await _create_space_sprint_list(client, auth_headers, workspace_id)
    create_res = await client.post(f"/api/v1/lists/{ids['list_id']}/tasks", json={"title": "Filtered"}, headers=auth_headers)
    task_id = create_res.json()["id"]

    # Update status
    await client.patch(f"/api/v1/tasks/{task_id}/status", json={"status": "in_progress"}, headers=auth_headers)

    # Filter
    res = await client.get(f"/api/v1/workspaces/{workspace_id}/tasks?status=in_progress", headers=auth_headers)
    assert res.status_code == 200
    titles = [t["title"] for t in res.json()]
    assert "Filtered" in titles


@pytest.mark.asyncio
async def test_update_task_status(client: AsyncClient, auth_headers: dict, workspace_id: str):
    ids = await _create_space_sprint_list(client, auth_headers, workspace_id)
    create_res = await client.post(f"/api/v1/lists/{ids['list_id']}/tasks", json={"title": "Status Test"}, headers=auth_headers)
    task_id = create_res.json()["id"]

    res = await client.patch(f"/api/v1/tasks/{task_id}/status", json={"status": "done"}, headers=auth_headers)
    assert res.status_code == 200
    assert res.json()["status"] == "done"


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient, auth_headers: dict, workspace_id: str):
    ids = await _create_space_sprint_list(client, auth_headers, workspace_id)
    create_res = await client.post(f"/api/v1/lists/{ids['list_id']}/tasks", json={"title": "Delete Me"}, headers=auth_headers)
    task_id = create_res.json()["id"]

    res = await client.delete(f"/api/v1/tasks/{task_id}", headers=auth_headers)
    assert res.status_code == 204
