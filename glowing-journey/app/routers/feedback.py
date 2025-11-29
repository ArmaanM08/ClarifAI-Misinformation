from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends

from app.db.models import Feedback
from app.db.session import get_db_session
from app.schemas import FeedbackRequest, FeedbackResponse

router = APIRouter(prefix="", tags=["feedback"])


@router.post("/analysis/{analysis_id}/feedback", response_model=FeedbackResponse)
async def submit_feedback(analysis_id: uuid.UUID, payload: FeedbackRequest, session=Depends(get_db_session)):
    claim_uuid = uuid.UUID(payload.claim_id) if payload.claim_id else None
    feedback = Feedback(
        analysis_id=analysis_id,
        claim_id=claim_uuid,
        user_id=payload.user_id,
        feedback=payload.feedback,
        label=payload.label,
    )
    session.add(feedback)
    await session.commit()
    await session.refresh(feedback)
    return FeedbackResponse(
        id=feedback.id,
        analysis_id=str(feedback.analysis_id),
        claim_id=str(feedback.claim_id) if feedback.claim_id else None,
        feedback=feedback.feedback,
        label=feedback.label,
        created_at=feedback.created_at,
    )
