from __future__ import annotations

import httpx


class SocialSignalService:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10)

    async def hacker_news_mentions(self, query: str) -> list[dict]:
        resp = await self.client.get("https://hn.algolia.com/api/v1/search", params={"query": query, "tags": "story"})
        resp.raise_for_status()
        hits = resp.json().get("hits", [])
        return [
            {
                "title": hit.get("title"),
                "url": hit.get("url"),
                "points": hit.get("points"),
                "created_at": hit.get("created_at"),
            }
            for hit in hits[:5]
        ]

    async def close(self) -> None:
        await self.client.aclose()
