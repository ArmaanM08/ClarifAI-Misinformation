from __future__ import annotations

import hashlib
import uuid
from typing import Any, Awaitable, Callable, Optional

import anyio
import structlog

try:  # pragma: no cover - optional dependency
    from chromadb import PersistentClient  # type: ignore
except Exception:  # noqa: BLE001
    PersistentClient = None
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.db.models import VectorCache

logger = structlog.get_logger(__name__)


class CacheService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client: Optional[Any] = None
        self._collection = None
        if PersistentClient is not None:
            try:
                self._client = PersistentClient(path=str(settings.chroma_persist_dir))
                self._collection = self._client.get_or_create_collection(name="analysis-cache")
            except Exception as exc:  # noqa: BLE001
                logger.warning("chroma_init_failed", error=str(exc))
        else:
            logger.warning("chroma_unavailable", reason="chromadb optional dependency missing")

    @staticmethod
    def fingerprint_text(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    async def find_duplicate(
        self,
        text: str,
        redis: Redis,
        session: AsyncSession,
        embed_fn: Callable[[str], Awaitable[list[float]]],
        threshold: float = 0.88,
    ) -> Optional[str]:
        fingerprint = self.fingerprint_text(text)
        cache_key = f"analysis:fingerprint:{fingerprint}"
        cached = await redis.get(cache_key)
        if cached:
            return cached.decode()

        embedding = await embed_fn(text)
        if self._collection is not None:
            result = await anyio.to_thread.run_sync(
                self._collection.query,
                query_embeddings=[embedding],
                n_results=1,
                include=["distances"],
            )
            ids = result.get("ids") or []
            distances = result.get("distances") or []
            if ids and distances and distances[0]:
                similarity = 1 - distances[0][0]
                if similarity >= threshold:
                    return ids[0][0]

        stmt = select(VectorCache).order_by(VectorCache.created_at.desc()).limit(50)
        rows = (await session.execute(stmt)).scalars().all()
        for row in rows:
            if not row.embedding:
                continue
            score = self._cosine_similarity(row.embedding, embedding)
            if score >= threshold:
                await redis.setex(cache_key, 3600, str(row.analysis_id).encode())
                return str(row.analysis_id)
        return None

    async def store_embedding(
        self,
        analysis_id: str,
        text: str,
        embedding: list[float],
        redis: Redis,
        session: AsyncSession,
        model: str,
    ) -> None:
        fingerprint = self.fingerprint_text(text)
        cache_key = f"analysis:fingerprint:{fingerprint}"
        await redis.setex(cache_key, 3600 * 24, str(analysis_id).encode())

        session.add(
            VectorCache(
                fingerprint=fingerprint,
                embedding_model=model,
                embedding=embedding,
                analysis_id=uuid.UUID(str(analysis_id)),
            )
        )
        await session.commit()

        if self._collection is not None:
            await anyio.to_thread.run_sync(
                self._collection.add,
                ids=[str(analysis_id)],
                embeddings=[embedding],
                metadatas=[{"fingerprint": fingerprint}],
                documents=[text[:2000]],
            )

    @staticmethod
    def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
        import math

        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if not norm_a or not norm_b:
            return 0.0
        return dot / (norm_a * norm_b)
