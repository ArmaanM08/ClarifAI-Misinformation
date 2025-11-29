from __future__ import annotations

import tldextract


class CredibilityService:
    def score_source(self, url: str | None) -> float:
        if not url:
            return 0.4
        domain = tldextract.extract(url).registered_domain
        if not domain:
            return 0.5
        if domain.endswith(".gov") or domain.endswith(".edu"):
            return 0.95
        trusted = {"apnews.com", "reuters.com", "bbc.com", "npr.org"}
        if domain in trusted:
            return 0.9
        questionable = {"infowars.com", "beforeitsnews.com"}
        if domain in questionable:
            return 0.2
        return 0.6

    def aggregate(self, evidences: list[dict]) -> dict[str, float]:
        if not evidences:
            return {"overall": 0.5}
        scores = [self.score_source(item.get("url")) for item in evidences]
        overall = sum(scores) / len(scores)
        return {"overall": round(overall, 2)}
