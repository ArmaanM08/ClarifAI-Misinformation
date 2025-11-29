from __future__ import annotations

import json
from typing import Any, Optional

from openai import AsyncOpenAI

from app.config import Settings

SUMMARY_PROMPT = """You are an analyst summarizing potentially misleading content.
Return a neutral, fact-focused summary in <=5 sentences that captures the main thesis and calls out notable claims."""

CLAIM_EXTRACTION_PROMPT = """Extract atomic factual claims from the provided text. Respond as JSON with an array under key `claims` where each entry has keys `claim_text` and `context`."""

ANALYSIS_PROMPT = """For each claim provide a verdict label in {Likely True, Possibly Misleading, Likely False, Cannot Determine},
confidence (0 to 1), and rationale plus loaded/bias language markers if present."""

FOLLOWUP_PROMPT = """Given low-confidence claims, produce at most 4 follow-up investigative steps. Each step must include:
- step_id
- description
- action_type (search, contact, cross_reference, timeline)
- success_criteria"""

EVIDENCE_SYNTH_PROMPT = """Given claim text and evidence snippets, synthesize an evidence summary and highlight credibility factors."""


class LLMService:
    def __init__(self, settings: Settings):
        if not settings.openai_api_key:
            raise RuntimeError("OPENAI_API_KEY is required")
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def _chat(self, prompt: str, content: str, temperature: float = 0.2) -> str:
        response = await self.client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": content},
            ],
        )
        return response.choices[0].message.content or ""

    async def summarize(self, text: str) -> str:
        return await self._chat(SUMMARY_PROMPT, text)

    async def extract_claims(self, text: str) -> list[dict[str, Any]]:
        raw = await self._chat(CLAIM_EXTRACTION_PROMPT, text)
        return self._coerce_json_list(raw)

    async def analyze_claims(self, claims: list[str], context: str) -> list[dict[str, Any]]:
        payload = {"claims": claims, "context": context}
        raw = await self._chat(ANALYSIS_PROMPT, json.dumps(payload))
        return self._coerce_json_list(raw)

    async def followup_plan(self, low_confidence_claims: list[dict[str, Any]]) -> list[dict[str, Any]]:
        raw = await self._chat(FOLLOWUP_PROMPT, json.dumps(low_confidence_claims))
        return self._coerce_json_list(raw)

    async def synthesize_evidence(self, claim: str, evidence_snippets: list[str]) -> str:
        payload = {"claim": claim, "evidence": evidence_snippets}
        return await self._chat(EVIDENCE_SYNTH_PROMPT, json.dumps(payload))

    async def embed(self, text: str) -> list[float]:
        response = await self.client.embeddings.create(model=self.settings.openai_embedding_model, input=text)
        return response.data[0].embedding

    def _coerce_json_list(self, raw: str) -> list[dict[str, Any]]:
        try:
            data = json.loads(raw)
            if isinstance(data, dict) and "claims" in data:
                data = data["claims"]
            if isinstance(data, list):
                return [item for item in data if isinstance(item, dict)]
        except json.JSONDecodeError:
            pass
        return []
