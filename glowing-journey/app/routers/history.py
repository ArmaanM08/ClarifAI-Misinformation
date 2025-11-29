from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select

from app.db.models import Analysis
from app.db.session import get_db_session
from app.routers.common import fetch_analysis_response
from app.schemas import AnalysisResponse, HistoryResponse

router = APIRouter(prefix="", tags=["history"])


@router.get("/analysis/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: uuid.UUID, session=Depends(get_db_session)):
    return await fetch_analysis_response(session, analysis_id)


@router.get("/analysis/{analysis_id}/export")
async def export_analysis(analysis_id: uuid.UUID, session=Depends(get_db_session)):
    analysis = await fetch_analysis_response(session, analysis_id)
    html = _render_html_export(analysis)
    return {"json": analysis.model_dump(), "html": html}


@router.get("/history", response_model=HistoryResponse)
async def list_history(
    session=Depends(get_db_session),
    user_id: str | None = Query(default=None),
    limit: int = Query(default=20, le=100),
):
    stmt = select(Analysis).order_by(Analysis.created_at.desc()).limit(limit)
    if user_id:
        stmt = stmt.where(Analysis.user_id == user_id)
    rows = (await session.execute(stmt)).scalars().all()
    payload = []
    for row in rows:
        payload.append(await fetch_analysis_response(session, row.id))
    return HistoryResponse(items=payload)


@router.delete("/history/{analysis_id}")
async def delete_history_item(analysis_id: uuid.UUID, session=Depends(get_db_session)):
    stmt = delete(Analysis).where(Analysis.id == analysis_id)
    result = await session.execute(stmt)
    await session.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return {"status": "deleted"}


def _render_html_export(analysis: AnalysisResponse) -> str:
    claim_rows = "".join(
        f"<li><strong>{claim.claim_text}</strong> — {claim.classification} ({claim.confidence:.2f})</li>"
        for claim in analysis.claims
    )
    return (
        f"<html><head><title>Misinformation Analysis {analysis.id}</title></head>"
        f"<body><h1>{analysis.summary or 'Analysis'}</h1><ul>{claim_rows}</ul></body></html>"
    )
