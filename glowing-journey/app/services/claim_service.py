from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Analysis, Claim, Evidence
from app.services.credibility_service import CredibilityService
from app.services.evidence_service import EvidenceService
from app.services.llm_service import LLMService


class ClaimService:
    def __init__(self, llm: LLMService, evidence: EvidenceService, credibility: CredibilityService):
        self.llm = llm
        self.evidence = evidence
        self.credibility = credibility

    async def create_claims(
        self,
        session: AsyncSession,
        analysis: Analysis,
        text: str,
    ) -> list[Claim]:
        extracted = await self.llm.extract_claims(text)
        claims_text = [item.get("claim_text") for item in extracted if item.get("claim_text")]
        analyses = await self.llm.analyze_claims(claims_text, text)

        claim_models: list[Claim] = []
        for claim_text, verdict in zip(claims_text, analyses, strict=False):
            claim_model = Claim(
                analysis_id=analysis.id,
                claim_text=claim_text,
                classification=verdict.get("verdict") or verdict.get("classification", "Cannot Determine"),
                confidence=float(verdict.get("confidence", 0.5)),
                loaded_language_flags=verdict.get("loaded_language_flags") or [],
                verdict_rationale=verdict.get("rationale"),
            )
            session.add(claim_model)
            claim_models.append(claim_model)
            await session.flush()
            await self._attach_evidence(session, claim_model, claim_text)
        return claim_models

    async def _attach_evidence(self, session: AsyncSession, claim: Claim, claim_text: str) -> None:
        evidences = await self.evidence.search(claim_text)
        for item in evidences:
            evidence = Evidence(
                claim_id=claim.id,
                provider=item.get("provider", "unknown"),
                title=item.get("title"),
                url=item.get("url"),
                snippet=item.get("snippet"),
                credibility_score=self.credibility.score_source(item.get("url")),
                metadata=item,
            )
            session.add(evidence)
            claim.evidences.append(evidence)
