from __future__ import annotations

import subprocess

from fastapi import APIRouter

from app.config import settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    """Health check endpoint."""
    git_sha = ""
    try:
        git_sha = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], text=True
        ).strip()
    except Exception:
        pass

    return {
        "status": "ok",
        "version": settings.app_version,
        "git_sha": git_sha,
    }


@router.get("/version")
async def version():
    """API version endpoint."""
    return {
        "api_version": "1",
        "build": settings.app_version,
    }
