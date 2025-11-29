from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, HttpUrl


class ScreenshotAnalysisRequest(BaseModel):
    image_base64: str = Field(..., description="Base64 encoded screenshot")
    device_meta: Optional[dict[str, Any]] = Field(default=None)
    user_id: Optional[str] = Field(default=None)
    agent_mode: Literal["off", "conservative", "aggressive"] = "conservative"


class UrlAnalysisRequest(BaseModel):
    url: HttpUrl
    user_id: Optional[str] = None
    agent_mode: Literal["off", "conservative", "aggressive"] = "conservative"


class EvidencePayload(BaseModel):
    id: str
    provider: str
    title: Optional[str] = None
    url: Optional[str] = None
    snippet: Optional[str] = None
    credibility_score: Optional[float] = None
    metadata: Optional[dict[str, Any]] = None


class ClaimPayload(BaseModel):
    id: str
    claim_text: str
    classification: str
    confidence: float
    loaded_language_flags: list[str] | None = None
    verdict_rationale: Optional[str] = None
    evidences: list[EvidencePayload] = []


class AgentPlanPayload(BaseModel):
    id: str
    mode: str
    plan: list[dict[str, Any]]
    executed_steps: list[dict[str, Any]]
    status: str


class AnalysisResponse(BaseModel):
    id: str
    source_type: str
    source_url: Optional[str] = None
    agent_mode: Optional[str] = None
    summary: Optional[str] = None
    language: Optional[str] = None
    ocr_text: Optional[str] = None
    timeline: Optional[list[dict[str, Any]]] = None
    credibility_scores: Optional[dict[str, Any]] = None
    claims: list[ClaimPayload]
    agent_plan: Optional[AgentPlanPayload] = None
    agent_logs: list[dict[str, Any]] | None = None
    provenance: Optional[dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class HistoryResponse(BaseModel):
    items: list[AnalysisResponse]


class FeedbackRequest(BaseModel):
    claim_id: str
    feedback: str
    user_id: Optional[str] = None
    label: Optional[str] = None


class WatchlistItemRequest(BaseModel):
    user_id: str
    label: str
    query: str


class WatchlistItemResponse(BaseModel):
    id: int
    user_id: str
    label: str
    query: str
    created_at: datetime


class AgentAnswerRequest(BaseModel):
    question_id: str
    answer: str


class FeedbackResponse(BaseModel):
    id: int
    analysis_id: str
    claim_id: Optional[str]
    feedback: str
    label: Optional[str]
    created_at: datetime
