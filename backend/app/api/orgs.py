from __future__ import annotations

import json
import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from app.api.deps import DB, CurrentUser, OrgAdmin
from app.models.org import Membership, Org, OrgRole
from app.models.take import Take
from app.models.user import User
from app.schemas.orgs import (
    ByoKeysRequest,
    ByoKeysResponse,
    InviteMemberRequest,
    MemberResponse,
    OrgAnalyticsResponse,
    OrgResponse,
)

router = APIRouter(prefix="/orgs", tags=["orgs"])


@router.get("/{org_id}", response_model=OrgResponse)
async def get_org(org_id: uuid.UUID, user: OrgAdmin, db: DB):
    """Get organization details."""
    result = await db.execute(select(Org).where(Org.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Org not found")
    return OrgResponse.model_validate(org)


@router.get("/{org_id}/members", response_model=list[MemberResponse])
async def list_members(org_id: uuid.UUID, user: OrgAdmin, db: DB):
    """List all members of an organization."""
    result = await db.execute(
        select(Membership, User)
        .join(User, Membership.user_id == User.id)
        .where(Membership.org_id == org_id)
    )
    rows = result.all()
    return [
        MemberResponse(
            user_id=m.user_id,
            email=u.email,
            role=m.role.value,
            created_at=m.created_at,
        )
        for m, u in rows
    ]


@router.post("/{org_id}/members", status_code=status.HTTP_201_CREATED)
async def invite_member(org_id: uuid.UUID, body: InviteMemberRequest, user: OrgAdmin, db: DB):
    """Invite a user to the organization."""
    # Check seat limit
    result = await db.execute(select(Org).where(Org.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Org not found")

    member_count = await db.execute(
        select(func.count(Membership.user_id)).where(Membership.org_id == org_id)
    )
    if member_count.scalar_one() >= org.seat_limit:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Seat limit reached")

    # Find or create user by email
    result = await db.execute(select(User).where(User.email == body.email))
    target_user = result.scalar_one_or_none()
    if not target_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    membership = Membership(
        user_id=target_user.id,
        org_id=org_id,
        role=OrgRole(body.role),
    )
    db.add(membership)
    target_user.org_id = org_id
    await db.flush()

    return {"status": "invited"}


@router.delete("/{org_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(org_id: uuid.UUID, user_id: uuid.UUID, user: OrgAdmin, db: DB):
    """Remove a member from the organization."""
    result = await db.execute(
        select(Membership).where(
            Membership.user_id == user_id, Membership.org_id == org_id
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Membership not found")

    await db.delete(membership)

    # Clear user's org_id
    result = await db.execute(select(User).where(User.id == user_id))
    target_user = result.scalar_one_or_none()
    if target_user:
        target_user.org_id = None

    await db.flush()


@router.get("/{org_id}/byo-keys", response_model=ByoKeysResponse)
async def get_byo_keys(org_id: uuid.UUID, user: OrgAdmin, db: DB):
    """Get which BYO keys are configured (never returns actual keys)."""
    result = await db.execute(select(Org).where(Org.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Org not found")

    config = json.loads(org.byo_keys_config) if org.byo_keys_config else {}
    return ByoKeysResponse(
        has_claude=bool(config.get("claude_api_key")),
        has_openai=bool(config.get("openai_api_key")),
        has_gemini=bool(config.get("gemini_api_key")),
        preferred_model=config.get("preferred_model"),
    )


@router.put("/{org_id}/byo-keys", response_model=ByoKeysResponse)
async def update_byo_keys(
    org_id: uuid.UUID, body: ByoKeysRequest, user: OrgAdmin, db: DB
):
    """Update BYO API keys for the organization."""
    result = await db.execute(select(Org).where(Org.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Org not found")

    config = json.loads(org.byo_keys_config) if org.byo_keys_config else {}
    if body.claude_api_key is not None:
        config["claude_api_key"] = body.claude_api_key
    if body.openai_api_key is not None:
        config["openai_api_key"] = body.openai_api_key
    if body.gemini_api_key is not None:
        config["gemini_api_key"] = body.gemini_api_key
    if body.preferred_model is not None:
        config["preferred_model"] = body.preferred_model

    # TODO: encrypt with KMS before storing
    org.byo_keys_config = json.dumps(config)
    await db.flush()

    return ByoKeysResponse(
        has_claude=bool(config.get("claude_api_key")),
        has_openai=bool(config.get("openai_api_key")),
        has_gemini=bool(config.get("gemini_api_key")),
        preferred_model=config.get("preferred_model"),
    )


@router.get("/{org_id}/analytics", response_model=OrgAnalyticsResponse)
async def get_org_analytics(org_id: uuid.UUID, user: OrgAdmin, db: DB):
    """Get aggregated analytics for the organization."""
    # Count speakers (members)
    speaker_count = await db.execute(
        select(func.count(Membership.user_id)).where(Membership.org_id == org_id)
    )
    speakers = speaker_count.scalar_one()

    # Count takes
    take_count = await db.execute(
        select(func.count(Take.id))
        .join(User, Take.user_id == User.id)
        .where(User.org_id == org_id)
    )
    takes = take_count.scalar_one()

    return OrgAnalyticsResponse(
        speakers=speakers,
        takes=takes,
        avg_scores_by_dimension={},
        trending=[],
    )
