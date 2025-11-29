from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.logging_config import configure_logging
from app.routers import agent, analyze, feedback, history, watchlist
from app.services import (
    AgentService,
    CacheService,
    ClaimService,
    CredibilityService,
    EvidenceService,
    ExtractionService,
    LLMService,
    OCRService,
    SocialSignalService,
    TimelineService,
)

configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event() -> None:
    app.state.settings = settings
    app.state.llm_service = LLMService(settings)
    app.state.ocr_service = OCRService(settings)
    app.state.evidence_service = EvidenceService(settings)
    app.state.credibility_service = CredibilityService()
    app.state.timeline_service = TimelineService()
    app.state.cache_service = CacheService(settings)
    app.state.claim_service = ClaimService(
        app.state.llm_service,
        app.state.evidence_service,
        app.state.credibility_service,
    )
    app.state.agent_service = AgentService(settings, app.state.llm_service)
    app.state.extraction_service = ExtractionService(settings)
    app.state.social_service = SocialSignalService()


@app.on_event("shutdown")
async def shutdown_event() -> None:
    if getattr(app.state, "extraction_service", None):
        await app.state.extraction_service.close()
    if getattr(app.state, "social_service", None):
        await app.state.social_service.close()


app.include_router(analyze.router)
app.include_router(history.router)
app.include_router(agent.router)
app.include_router(watchlist.router)
app.include_router(feedback.router)
