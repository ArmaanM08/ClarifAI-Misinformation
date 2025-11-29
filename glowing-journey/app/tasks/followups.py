from __future__ import annotations

import asyncio
import uuid

import structlog
from redis.asyncio import Redis
from sqlalchemy import select

from app.config import settings
from app.db.models import AgentLog, AgentPlan
from app.db.session import AsyncSessionFactory
from app.tasks import celery_app

logger = structlog.get_logger(__name__)


@celery_app.task(name="agent.followup")
def run_followup(analysis_id: str, step: dict) -> None:
    asyncio.run(_execute_step(analysis_id, step))


async def _execute_step(analysis_id: str, step: dict) -> None:
    redis = Redis.from_url(settings.redis_url)
    async with AsyncSessionFactory() as session:
        analysis_uuid = uuid.UUID(str(analysis_id))
        log = AgentLog(
            analysis_id=analysis_uuid,
            level="info",
            message=f"Executing step {step.get('step_id')}",
            payload=step,
        )
        session.add(log)
        plan_stmt = select(AgentPlan).where(AgentPlan.analysis_id == analysis_uuid)
        plan = (await session.execute(plan_stmt)).scalar_one_or_none()
        if plan:
            executed = list(plan.executed_steps or [])
            executed.append(step)
            plan.executed_steps = executed
        await session.commit()
    await redis.publish(f"agent:logs:{analysis_id}", f"Completed {step.get('step_id')}".encode())
    await redis.aclose()
    logger.info("followup_step_logged", analysis_id=analysis_id, step=step.get("step_id"))
