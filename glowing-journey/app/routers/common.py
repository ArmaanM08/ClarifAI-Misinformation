from __future__ import annotations

import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.models import Analysis, Claim
from app.schemas import AnalysisResponse


async def fetch_analysis_response(session, analysis_id: uuid.UUID) -> AnalysisResponse:
    stmt = (
        select(Analysis)
        .where(Analysis.id == analysis_id)
        .options(
            selectinload(Analysis.claims).selectinload(Claim.evidences),
            selectinload(Analysis.agent_plan),
            selectinload(Analysis.logs),
        )
    )
    result = await session.execute(stmt)
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return AnalysisResponse(
        id=str(analysis.id),
        source_type=analysis.source_type,
        source_url=analysis.source_url,
        agent_mode=analysis.agent_mode,
        summary=analysis.summary,
        language=analysis.language,
        ocr_text=analysis.ocr_text,
        timeline=analysis.timeline,
        credibility_scores=analysis.credibility_scores,
        claims=[
            {
                "id": str(claim.id),
                "claim_text": claim.claim_text,
                "classification": claim.classification,
                "confidence": claim.confidence,
                "loaded_language_flags": claim.loaded_language_flags,
                "verdict_rationale": claim.verdict_rationale,
                "evidences": [
                    {
                        "id": str(ev.id),
                        "provider": ev.provider,
                        "title": ev.title,
                        "url": ev.url,
                        "snippet": ev.snippet,
                        "credibility_score": ev.credibility_score,
                        "metadata": ev.metadata,
                    }
                    for ev in claim.evidences
                ],
            }
            for claim in analysis.claims
        ],
        agent_plan=
        {
            "id": str(analysis.agent_plan.id),
            "mode": analysis.agent_plan.mode,
            "plan": analysis.agent_plan.plan,
            "executed_steps": analysis.agent_plan.executed_steps,
            "status": analysis.agent_plan.status,
        }
        if analysis.agent_plan
        else None,
        agent_logs=[
            {
                "id": log.id,
                "level": log.level,
                "message": log.message,
                "payload": log.payload,
                "created_at": log.created_at,
            }
            for log in analysis.logs
        ],
        provenance=analysis.provenance,
        created_at=analysis.created_at,
        updated_at=analysis.updated_at,
    )
