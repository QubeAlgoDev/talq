"""Talq backend — FastAPI app factory."""

from __future__ import annotations

import structlog
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.services.usage import UsageLimitExceeded


def create_app() -> FastAPI:
    app = FastAPI(
        title="Talq API",
        description="AI practice studio for high-stakes speaking",
        version=settings.app_version,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
    )

    _configure_logging()
    _configure_middleware(app)
    _configure_exception_handlers(app)
    _configure_routes(app)
    _configure_observability(app)

    return app


def _configure_logging() -> None:
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer()
            if settings.app_debug
            else structlog.processors.JSONRenderer(),
        ],
        logger_factory=structlog.PrintLoggerFactory(),
    )


def _configure_middleware(app: FastAPI) -> None:
    from app.middleware import RequestLoggingMiddleware

    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def _configure_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(UsageLimitExceeded)
    async def usage_limit_handler(request: Request, exc: UsageLimitExceeded):
        return JSONResponse(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            content={
                "type": "https://talq.app/errors/usage-limit",
                "title": exc.title,
                "detail": exc.detail,
                "reset_at": exc.reset_at.isoformat(),
                "booster_offered": {
                    "sku": "pro_booster_500",
                    "price_cents": 999,
                },
            },
        )


def _configure_routes(app: FastAPI) -> None:
    from app.api import (
        auth,
        billing,
        briefings,
        health,
        orgs,
        panels,
        questions,
        takes,
        usage_routes,
        webhooks,
    )

    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(panels.router)
    app.include_router(questions.router)
    app.include_router(takes.router)
    app.include_router(briefings.router)
    app.include_router(billing.router)
    app.include_router(usage_routes.router)
    app.include_router(orgs.router)
    app.include_router(webhooks.router)


def _configure_observability(app: FastAPI) -> None:
    if settings.sentry_dsn:
        import sentry_sdk
        from sentry_sdk.integrations.fastapi import FastApiIntegration

        sentry_sdk.init(
            dsn=settings.sentry_dsn,
            integrations=[FastApiIntegration()],
            traces_sample_rate=0.1 if settings.is_production else 1.0,
        )

    if settings.posthog_api_key:
        import posthog

        posthog.api_key = settings.posthog_api_key
        posthog.host = settings.posthog_host


app = create_app()
