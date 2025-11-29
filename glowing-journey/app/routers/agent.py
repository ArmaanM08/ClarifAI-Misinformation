from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sse_starlette.sse import EventSourceResponse

from app.db.models import Analysis
from app.db.session import get_db_session
from app.dependencies import get_redis
from app.schemas import AgentAnswerRequest
from app.services.agent_service import AgentService

router = APIRouter(prefix="/agent", tags=["agent"])


@router.post("/{analysis_id}/answer")
async def submit_agent_answer(
    analysis_id: uuid.UUID,
    payload: AgentAnswerRequest,
    request: Request,
    session=Depends(get_db_session),
    redis=Depends(get_redis),
):
    agent_service: AgentService = request.app.state.agent_service
    await agent_service.log(
        session,
        redis,
        str(analysis_id),
        f"Answer received for {payload.question_id}",
        payload.dict(),
    )
    return {"status": "queued"}


@router.post("/{analysis_id}/followups")
async def trigger_followups(
    analysis_id: uuid.UUID,
    request: Request,
    session=Depends(get_db_session),
    redis=Depends(get_redis),
):
    stmt = select(Analysis).options(selectinload(Analysis.claims)).where(Analysis.id == analysis_id)
    result = await session.execute(stmt)
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    agent_service: AgentService = request.app.state.agent_service
    plan = await agent_service.maybe_schedule_followups(session, redis, analysis, analysis.claims)
    return {"status": "scheduled" if plan else "skipped"}


@router.get("/stream/{analysis_id}")
async def stream_agent_logs(analysis_id: uuid.UUID, request: Request, redis=Depends(get_redis)):
    agent_service: AgentService = request.app.state.agent_service

    async def event_generator():
        async for log_line in agent_service.stream_logs(redis, str(analysis_id)):
            if await request.is_disconnected():
                break
            yield {"event": "log", "data": log_line}

    return EventSourceResponse(event_generator())
