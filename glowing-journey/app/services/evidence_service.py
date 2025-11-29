from __future__ import annotations

import asyncio
from typing import Any

import httpx
import structlog
from duckduckgo_search import AsyncDDGS

from app.config import Settings

logger = structlog.get_logger(__name__)


class EvidenceService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = httpx.AsyncClient(timeout=15)

    async def search(self, claim_text: str) -> list[dict[str, Any]]:
        tasks = []
        if self.settings.serpapi_key:
            tasks.append(self._serpapi_search(claim_text))
        if self.settings.newsapi_key:
            tasks.append(self._newsapi_search(claim_text))
        if self.settings.duckduckgo_fallback or not tasks:
            tasks.append(self._duckduckgo_search(claim_text))

        responses = await asyncio.gather(*tasks, return_exceptions=True)
        merged: list[dict[str, Any]] = []
        for response in responses:
            if isinstance(response, Exception):
                logger.warning("evidence_provider_failed", error=str(response))
                continue
            provider_name, payload = response
            logger.info("evidence_provider_used", provider=provider_name, items=len(payload))
            merged.extend(payload)
        return merged

    async def _serpapi_search(self, query: str):
        params = {"engine": "google", "q": query, "api_key": self.settings.serpapi_key}
        resp = await self.client.get("https://serpapi.com/search", params=params)
        resp.raise_for_status()
        data = resp.json()
        results = []
        for item in data.get("organic_results", [])[:5]:
            results.append(
                {
                    "provider": "serpapi",
                    "title": item.get("title"),
                    "url": item.get("link"),
                    "snippet": item.get("snippet"),
                    "credibility_score": 0.7,
                }
            )
        return "serpapi", results

    async def _newsapi_search(self, query: str):
        params = {"q": query, "apiKey": self.settings.newsapi_key, "pageSize": 5, "language": "en"}
        resp = await self.client.get("https://newsapi.org/v2/everything", params=params)
        resp.raise_for_status()
        data = resp.json()
        results = []
        for article in data.get("articles", [])[:5]:
            results.append(
                {
                    "provider": "newsapi",
                    "title": article.get("title"),
                    "url": article.get("url"),
                    "snippet": article.get("description"),
                    "credibility_score": 0.8,
                }
            )
        return "newsapi", results

    async def _duckduckgo_search(self, query: str):
        items: list[dict[str, Any]] = []
        async with AsyncDDGS() as ddgs:
            async for result in ddgs.text(query, safesearch="moderate", max_results=5):
                items.append(
                    {
                        "provider": "duckduckgo",
                        "title": result.get("title"),
                        "url": result.get("href"),
                        "snippet": result.get("body"),
                        "credibility_score": 0.5,
                        "metadata": result,
                    }
                )
        return "duckduckgo", items
