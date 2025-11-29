from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx
from bs4 import BeautifulSoup
from readability import Document

from app.config import Settings


@dataclass
class ExtractionResult:
    url: str
    title: str | None
    text: str
    html: str | None
    metadata: dict[str, Any]


class ExtractionService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = httpx.AsyncClient(timeout=20)

    async def fetch_url(self, url: str) -> ExtractionResult:
        response = await self._client.get(url, headers={"User-Agent": "AgenticMisinformationBot/1.0"})
        response.raise_for_status()
        doc = Document(response.text)
        content_html = doc.summary(html_partial=True)
        soup = BeautifulSoup(content_html, "html.parser")
        text = soup.get_text(separator=" ")
        metadata = {
            "title": doc.title(),
            "url": str(response.url),
            "content_length": len(response.content),
        }
        return ExtractionResult(url=str(response.url), title=doc.title(), text=text, html=content_html, metadata=metadata)

    async def close(self) -> None:
        await self._client.aclose()
