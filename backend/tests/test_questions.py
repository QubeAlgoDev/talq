"""Tests for questions CRUD endpoints."""

import pytest
from httpx import AsyncClient

from app.models.user import User


@pytest.mark.asyncio
async def test_create_question(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    # Create a panel first
    panel_resp = await client.post(
        "/panels", json={"name": "Test Panel"}, headers=auth_headers
    )
    panel_id = panel_resp.json()["id"]

    response = await client.post(
        f"/panels/{panel_id}/questions",
        json={"text": "How do you govern agent autonomy?", "reference": "Key points: ..."},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["text"] == "How do you govern agent autonomy?"
    assert data["reference"] == "Key points: ..."
    assert data["position"] == 0


@pytest.mark.asyncio
async def test_question_position_auto_increment(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    panel_resp = await client.post(
        "/panels", json={"name": "Multi-Q Panel"}, headers=auth_headers
    )
    panel_id = panel_resp.json()["id"]

    q1 = await client.post(
        f"/panels/{panel_id}/questions",
        json={"text": "First question"},
        headers=auth_headers,
    )
    q2 = await client.post(
        f"/panels/{panel_id}/questions",
        json={"text": "Second question"},
        headers=auth_headers,
    )

    assert q1.json()["position"] == 0
    assert q2.json()["position"] == 1


@pytest.mark.asyncio
async def test_update_question(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    panel_resp = await client.post(
        "/panels", json={"name": "Update Q Panel"}, headers=auth_headers
    )
    panel_id = panel_resp.json()["id"]

    q_resp = await client.post(
        f"/panels/{panel_id}/questions",
        json={"text": "Original text"},
        headers=auth_headers,
    )
    q_id = q_resp.json()["id"]

    response = await client.patch(
        f"/panels/{panel_id}/questions/{q_id}",
        json={"text": "Updated text"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["text"] == "Updated text"


@pytest.mark.asyncio
async def test_delete_question(client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers):
    panel_resp = await client.post(
        "/panels", json={"name": "Del Q Panel"}, headers=auth_headers
    )
    panel_id = panel_resp.json()["id"]

    q_resp = await client.post(
        f"/panels/{panel_id}/questions",
        json={"text": "To delete"},
        headers=auth_headers,
    )
    q_id = q_resp.json()["id"]

    response = await client.delete(
        f"/panels/{panel_id}/questions/{q_id}", headers=auth_headers
    )
    assert response.status_code == 204
