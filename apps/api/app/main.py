"""card.io FastAPI application entrypoint.

MEDICAL DISCLAIMER: This is a clinical decision-support prototype. It is NOT a
diagnostic replacement and NOT approved medical software. All AI output is a
suggestion requiring physician validation.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import auth, dashboard, reports, studies
from app.bootstrap import run_bootstrap
from app.core.config import settings


@asynccontextmanager
async def lifespan(_: FastAPI):
    run_bootstrap()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="AI-assisted Coronary CT Angiography analysis (prototype, not for diagnosis).",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {"status": "ok", "environment": settings.environment}


@app.get("/disclaimer", tags=["meta"])
def disclaimer() -> dict:
    return {
        "disclaimer": [
            "AI-assisted analysis only",
            "Not intended for autonomous diagnosis",
            "Requires physician validation",
        ]
    }


for r in (auth.router, studies.router, reports.router, dashboard.router):
    app.include_router(r, prefix=settings.api_v1_prefix)
