"""Tests for panels CRUD endpoints."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


@pytest.mark.asyncio
async def test_create_panel(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    response = await client.post(
        "/panels",
        json={"name": "AI Governance", "event": "SXSW 2026"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "AI Governance"
    assert data["event"] == "SXSW 2026"
    assert data["questions"] == []
    assert "id" in data


@pytest.mark.asyncio
async def test_list_panels(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    # Create two panels
    await client.post("/panels", json={"name": "Panel A"}, headers=auth_headers)
    await client.post("/panels", json={"name": "Panel B"}, headers=auth_headers)

    response = await client.get("/panels", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    names = {p["name"] for p in data}
    assert "Panel A" in names
    assert "Panel B" in names


@pytest.mark.asyncio
async def test_get_panel(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    create_resp = await client.post(
        "/panels", json={"name": "Test Panel"}, headers=auth_headers
    )
    panel_id = create_resp.json()["id"]

    response = await client.get(f"/panels/{panel_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Test Panel"


@pytest.mark.asyncio
async def test_update_panel(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    create_resp = await client.post(
        "/panels", json={"name": "Old Name"}, headers=auth_headers
    )
    panel_id = create_resp.json()["id"]

    response = await client.patch(
        f"/panels/{panel_id}",
        json={"name": "New Name", "event": "Updated Event"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"
    assert response.json()["event"] == "Updated Event"


@pytest.mark.asyncio
async def test_delete_panel(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    create_resp = await client.post(
        "/panels", json={"name": "To Delete"}, headers=auth_headers
    )
    panel_id = create_resp.json()["id"]

    response = await client.delete(f"/panels/{panel_id}", headers=auth_headers)
    assert response.status_code == 204

    get_resp = await client.get(f"/panels/{panel_id}", headers=auth_headers)
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_get_panel_not_found(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    import uuid
    response = await client.get(f"/panels/{uuid.uuid4()}", headers=auth_headers)
    assert response.status_code == 404
