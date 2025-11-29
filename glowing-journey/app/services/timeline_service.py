from __future__ import annotations

from datetime import datetime
from typing import Any


class TimelineService:
    def build_timeline(self, evidences: list[dict[str, Any]]) -> list[dict[str, Any]]:
        timeline: list[dict[str, Any]] = []
        for item in evidences:
            published = item.get("metadata", {}).get("publishedAt") or item.get("published_at")
            if not published:
                continue
            try:
                timestamp = datetime.fromisoformat(published.replace("Z", "+00:00"))
            except ValueError:
                continue
            timeline.append(
                {
                    "timestamp": timestamp.isoformat(),
                    "title": item.get("title"),
                    "url": item.get("url"),
                    "summary": item.get("snippet"),
                }
            )
        timeline.sort(key=lambda entry: entry["timestamp"])
        return timeline
