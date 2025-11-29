from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select

from app.db.models import WatchlistItem
from app.db.session import get_db_session
from app.schemas import WatchlistItemRequest, WatchlistItemResponse

router = APIRouter(prefix="", tags=["watchlist"])


@router.get("/watchlist", response_model=list[WatchlistItemResponse])
async def list_watchlist(user_id: str = Query(...), session=Depends(get_db_session)):
    stmt = select(WatchlistItem).where(WatchlistItem.user_id == user_id).order_by(WatchlistItem.created_at.desc())
    rows = (await session.execute(stmt)).scalars().all()
    return [
        WatchlistItemResponse(
            id=row.id,
            user_id=row.user_id,
            label=row.label,
            query=row.query,
            created_at=row.created_at,
        )
        for row in rows
    ]


@router.post("/watchlist", response_model=WatchlistItemResponse)
async def add_watchlist_item(payload: WatchlistItemRequest, session=Depends(get_db_session)):
    item = WatchlistItem(user_id=payload.user_id, label=payload.label, query=payload.query)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return WatchlistItemResponse(
        id=item.id,
        user_id=item.user_id,
        label=item.label,
        query=item.query,
        created_at=item.created_at,
    )


@router.delete("/watchlist/{item_id}")
async def delete_watchlist_item(item_id: int, session=Depends(get_db_session)):
    stmt = delete(WatchlistItem).where(WatchlistItem.id == item_id)
    result = await session.execute(stmt)
    await session.commit()
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    return {"status": "deleted"}
