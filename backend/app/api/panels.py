from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import DB, CurrentUser
from app.models.panel import Panel
from app.models.question import Question
from app.models.take import Take
from app.schemas.panels import PanelCreate, PanelDetail, PanelSummary, PanelUpdate

router = APIRouter(prefix="/panels", tags=["panels"])


@router.get("", response_model=list[PanelSummary])
async def list_panels(user: CurrentUser, db: DB):
    """List all panels for the current user."""
    result = await db.execute(
        select(Panel)
        .where(Panel.user_id == user.id)
        .options(selectinload(Panel.questions))
        .order_by(Panel.created_at.desc())
    )
    panels = result.scalars().all()

    summaries = []
    for panel in panels:
        summaries.append(PanelSummary(
            id=panel.id,
            name=panel.name,
            event=panel.event,
            created_at=panel.created_at,
            questions_count=len(panel.questions),
        ))
    return summaries


@router.post("", response_model=PanelDetail, status_code=status.HTTP_201_CREATED)
async def create_panel(body: PanelCreate, user: CurrentUser, db: DB):
    """Create a new panel."""
    panel = Panel(
        user_id=user.id,
        org_id=user.org_id,
        name=body.name,
        event=body.event,
    )
    db.add(panel)
    await db.flush()
    return PanelDetail(
        id=panel.id,
        name=panel.name,
        event=panel.event,
        created_at=panel.created_at,
        questions=[],
    )


@router.get("/{panel_id}", response_model=PanelDetail)
async def get_panel(panel_id: uuid.UUID, user: CurrentUser, db: DB):
    """Get a panel with its questions."""
    result = await db.execute(
        select(Panel)
        .where(Panel.id == panel_id, Panel.user_id == user.id)
        .options(selectinload(Panel.questions))
    )
    panel = result.scalar_one_or_none()
    if not panel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Panel not found")
    return PanelDetail.model_validate(panel)


@router.patch("/{panel_id}", response_model=PanelDetail)
async def update_panel(panel_id: uuid.UUID, body: PanelUpdate, user: CurrentUser, db: DB):
    """Update a panel's name or event."""
    result = await db.execute(
        select(Panel)
        .where(Panel.id == panel_id, Panel.user_id == user.id)
        .options(selectinload(Panel.questions))
    )
    panel = result.scalar_one_or_none()
    if not panel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Panel not found")

    if body.name is not None:
        panel.name = body.name
    if body.event is not None:
        panel.event = body.event
    await db.flush()

    return PanelDetail.model_validate(panel)


@router.delete("/{panel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_panel(panel_id: uuid.UUID, user: CurrentUser, db: DB):
    """Delete a panel and all its questions/takes."""
    result = await db.execute(
        select(Panel).where(Panel.id == panel_id, Panel.user_id == user.id)
    )
    panel = result.scalar_one_or_none()
    if not panel:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Panel not found")

    await db.delete(panel)
    await db.flush()
