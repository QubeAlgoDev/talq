from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import DB, CurrentUser
from app.integrations.clerk import verify_clerk_token
from app.models.user import PlanType, User
from app.schemas.auth import (
    AuthExchangeRequest,
    AuthExchangeResponse,
    AuthMeResponse,
    UsageSummary,
    UserResponse,
)
from app.services import analytics, usage

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/exchange", response_model=AuthExchangeResponse)
async def exchange_token(body: AuthExchangeRequest, db: DB):
    """Exchange a Clerk token for a Talq session. Creates user on first sign-in."""
    try:
        claims = await verify_clerk_token(body.clerk_token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid Clerk token"
        ) from None

    auth_id = claims["sub"]
    email = claims.get("email", claims.get("email_addresses", [{}])[0].get("email_address", ""))

    # Find or create user
    result = await db.execute(select(User).where(User.auth_provider_id == auth_id))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            email=email,
            auth_provider_id=auth_id,
            plan=PlanType.FREE,
            trial_started_at=datetime.now(UTC),
        )
        db.add(user)
        await db.flush()
        analytics.track_signup(user.id, "free")

    return AuthExchangeResponse(
        user=UserResponse.model_validate(user),
        token=body.clerk_token,  # Pass through for now; can issue own JWT later
    )


@router.get("/me", response_model=AuthMeResponse)
async def get_me(user: CurrentUser, db: DB):
    """Return current user profile and usage summary."""
    usage_data = await usage.get_current_usage(db, user)

    return AuthMeResponse(
        user=UserResponse.model_validate(user),
        plan=user.plan.value,
        usage=UsageSummary(**usage_data),
    )
