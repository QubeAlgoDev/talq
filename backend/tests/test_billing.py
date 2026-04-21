"""Tests for billing endpoints."""

import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock

from app.models.user import User


@pytest.mark.asyncio
async def test_get_plan_free_user(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    response = await client.get("/billing/plan", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["plan"] == "free"
    assert data["will_renew"] is False


@pytest.mark.asyncio
async def test_checkout_invalid_tier(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    response = await client.post(
        "/billing/checkout",
        json={"tier": "invalid_tier"},
        headers=auth_headers,
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_checkout_valid_tier(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    with patch(
        "app.integrations.stripe_client.create_checkout_session",
        new_callable=AsyncMock,
        return_value="https://checkout.stripe.com/test",
    ):
        response = await client.post(
            "/billing/checkout",
            json={"tier": "pro_monthly"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert "stripe_checkout_url" in response.json()


@pytest.mark.asyncio
async def test_booster_invalid_sku(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    response = await client.post(
        "/billing/booster",
        json={"sku": "fake_sku"},
        headers=auth_headers,
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_cancel_no_subscription(
    client: AsyncClient, test_user: User, mock_clerk_verify, auth_headers
):
    response = await client.post("/billing/cancel", headers=auth_headers)
    assert response.status_code == 404
