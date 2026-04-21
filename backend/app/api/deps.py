"""Shared FastAPI dependencies — auth, DB session, current user."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.integrations.clerk import verify_clerk_token
from app.models.org import Membership, OrgRole
from app.models.user import User


async def get_current_user_id(
    authorization: Annotated[str, Header()],
) -> str:
    """Extract and verify the Clerk JWT from the Authorization header."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token format"
        )

    token = authorization.removeprefix("Bearer ")
    try:
        claims = await verify_clerk_token(token)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
        ) from None

    return claims["sub"]


async def get_current_user(
    auth_provider_id: Annotated[str, Depends(get_current_user_id)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Load the full User object from the database."""
    result = await db.execute(select(User).where(User.auth_provider_id == auth_provider_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


async def require_org_admin(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Require the current user to be an org owner or admin."""
    if not user.org_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not part of an organization",
        )

    result = await db.execute(
        select(Membership).where(
            Membership.user_id == user.id,
            Membership.org_id == user.org_id,
            Membership.role.in_([OrgRole.OWNER, OrgRole.ADMIN]),
        )
    )
    membership = result.scalar_one_or_none()
    if not membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Requires org admin role"
        )
    return user


# Type aliases for cleaner route signatures
DB = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]
OrgAdmin = Annotated[User, Depends(require_org_admin)]
