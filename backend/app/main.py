"""GEI backend — FastAPI application entrypoint.

Run locally:
    uvicorn app.main:app --reload --port 8000
"""
from fastapi import FastAPI

from .core.config import settings
from .routers import (
    consents,
    content,
    consultations,
    development,
    families,
    finance,
    games,
    knowledge,
    stories,
    auth,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Generasi Emas Indonesia — API backend for family education, "
            "child development, and AI-assisted parenting consultation."
        ),
    )

    @app.get("/health", tags=["system"])
    def health():
        return {"status": "ok", "app": settings.app_name, "version": settings.app_version}

    app.include_router(auth.router)
    app.include_router(families.router)
    app.include_router(content.router)
    app.include_router(development.router)
    app.include_router(consultations.router)
    app.include_router(finance.router)
    app.include_router(consents.router)
    app.include_router(knowledge.router)
    app.include_router(stories.router)
    app.include_router(games.router)
    return app


app = create_app()
