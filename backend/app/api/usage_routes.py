from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import DB, CurrentUser
from app.schemas.usage import UsageCurrentResponse
from app.services import usage

router = APIRouter(prefix="/usage", tags=["usage"])


@router.get("/current", response_model=UsageCurrentResponse)
async def get_current_usage(user: CurrentUser, db: DB):
    """Get the current user's usage summary for the billing period."""
    data = await usage.get_current_usage(db, user)
    return UsageCurrentResponse(**data)
