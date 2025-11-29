from __future__ import annotations

import base64
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from app.config import Settings, get_settings
from app.db.models import Analysis
from app.db.session import get_db_session
from app.dependencies import get_redis
from app.schemas import AnalysisResponse, ScreenshotAnalysisRequest, UrlAnalysisRequest
from app.services import AgentService, ClaimService, ExtractionService, LLMService, OCRService
from app.services.cache_service import CacheService
from app.services.credibility_service import CredibilityService
from app.services.timeline_service import TimelineService
from app.routers.common import fetch_analysis_response
from app.utils.lang import detect_language
from app.utils.text import decode_base64_image, extract_urls, sanitize_text

router = APIRouter(tags=["analysis"])


async def _run_pipeline(
    *,
    request: Request,
    session,
    redis,
    text: str,
    source_type: str,
    source_url: str | None,
    user_id: str | None,
    agent_mode: str,
    provenance: dict[str, Any],
) -> AnalysisResponse:
    settings: Settings = getattr(request.app.state, "settings", get_settings())
    llm: LLMService = request.app.state.llm_service
    claim_service: ClaimService = request.app.state.claim_service
    credibility: CredibilityService = request.app.state.credibility_service
    cache_service: CacheService = request.app.state.cache_service
    timeline_service: TimelineService = request.app.state.timeline_service
    agent_service: AgentService = request.app.state.agent_service

    language = detect_language(text)
    summary = await llm.summarize(text)

    duplicate_id = await cache_service.find_duplicate(text, redis, session, llm.embed)
    if duplicate_id:
        return await fetch_analysis_response(session, uuid.UUID(duplicate_id))

    analysis = Analysis(
        user_id=user_id,
        source_type=source_type,
        source_url=source_url,
        agent_mode=agent_mode,
        language=language,
        summary=summary,
        ocr_text=text if source_type == "screenshot" else None,
        provenance=provenance,
    )
    session.add(analysis)
    await session.flush()

    claims = await claim_service.create_claims(session, analysis, text)
    all_evidence_dicts = [
        {
            "url": ev.url,
            "title": ev.title,
            "snippet": ev.snippet,
            "metadata": ev.metadata,
        }
        for claim in claims
        for ev in claim.evidences
    ]
    analysis.timeline = timeline_service.build_timeline(all_evidence_dicts)
    analysis.credibility_scores = credibility.aggregate(all_evidence_dicts)

    await session.commit()

    embedding = await llm.embed(text)
    await cache_service.store_embedding(str(analysis.id), text, embedding, redis, session, llm.settings.openai_embedding_model)

    await agent_service.maybe_schedule_followups(session, redis, analysis, claims)

    return await fetch_analysis_response(session, analysis.id)


@router.post("/analyze-screenshot", response_model=AnalysisResponse)
async def analyze_screenshot(
    payload: ScreenshotAnalysisRequest,
    request: Request,
    session=Depends(get_db_session),
    redis=Depends(get_redis),
):
    image_bytes = decode_base64_image(payload.image_base64)
    if len(image_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image too large")
    ocr_service: OCRService = request.app.state.ocr_service
    text = sanitize_text(await ocr_service.extract_text(image_bytes))
    if not text:
        raise HTTPException(status_code=400, detail="Unable to extract text from screenshot")
    urls = extract_urls(text)
    provenance = {"device_meta": payload.device_meta, "extracted_urls": urls}
    config: Settings = getattr(request.app.state, "settings", get_settings())
    agent_mode = payload.agent_mode or config.default_agent_mode
    return await _run_pipeline(
        request=request,
        session=session,
        redis=redis,
        text=text,
        source_type="screenshot",
        source_url=None,
        user_id=payload.user_id,
        agent_mode=agent_mode,
        provenance=provenance,
    )


@router.post("/analyze-url", response_model=AnalysisResponse)
async def analyze_url(
    payload: UrlAnalysisRequest,
    request: Request,
    session=Depends(get_db_session),
    redis=Depends(get_redis),
):
    extraction_service: ExtractionService = request.app.state.extraction_service
    result = await extraction_service.fetch_url(str(payload.url))
    text = sanitize_text(result.text)
    if not text:
        raise HTTPException(status_code=400, detail="Unable to extract article text")
    config: Settings = getattr(request.app.state, "settings", get_settings())
    agent_mode = payload.agent_mode or config.default_agent_mode
    provenance = {"extraction": result.metadata}
    return await _run_pipeline(
        request=request,
        session=session,
        redis=redis,
        text=text,
        source_type="url",
        source_url=result.url,
        user_id=payload.user_id,
        agent_mode=agent_mode,
        provenance=provenance,
    )
