from __future__ import annotations

import asyncio
import uuid
from typing import Iterable

import structlog
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.db.models import AgentLog, AgentPlan, Analysis, Claim
from app.services.llm_service import LLMService
from app.tasks.followups import run_followup

logger = structlog.get_logger(__name__)


class AgentService:
    def __init__(self, settings: Settings, llm: LLMService):
        self.settings = settings
        self.llm = llm

    def _channel(self, analysis_id: str) -> str:
        return f"agent:logs:{analysis_id}"

    async def log(self, session: AsyncSession, redis: Redis, analysis_id: str, message: str, payload=None) -> AgentLog:
        entry = AgentLog(analysis_id=uuid.UUID(str(analysis_id)), level="info", message=message, payload=payload)
        session.add(entry)
        await session.commit()
        if redis:
            await redis.publish(self._channel(analysis_id), message.encode())
        return entry

    async def maybe_schedule_followups(
        self,
        session: AsyncSession,
        redis: Redis,
        analysis: Analysis,
        claims: Iterable[Claim],
    ) -> AgentPlan | None:
        if analysis.agent_mode == "off":
            return None
        low_conf = [claim for claim in claims if claim.confidence < self.settings.followup_confidence_threshold]
        if not low_conf:
            return None
        plan_steps = await self.llm.followup_plan(
            [{"claim": claim.claim_text, "confidence": claim.confidence} for claim in low_conf]
        )
        if not plan_steps:
            return None
        plan_steps = plan_steps[: self.settings.max_agent_steps]
        plan = AgentPlan(analysis_id=analysis.id, mode=analysis.agent_mode, plan=plan_steps, executed_steps=[])
        session.add(plan)
        await session.commit()
        for step in plan_steps:
            run_followup.delay(str(analysis.id), step)
            await self.log(session, redis, str(analysis.id), f"Queued followup {step.get('step_id')}")
        return plan

    async def stream_logs(self, redis: Redis, analysis_id: str):
        channel = self._channel(analysis_id)
        pubsub = redis.pubsub()
        await pubsub.subscribe(channel)
        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=5)
                if message and message.get("data"):
                    yield message["data"].decode()
                await asyncio.sleep(0.1)
        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.close()
