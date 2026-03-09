"""
Pydantic models (schemas) for all API request/response bodies.
Shared across REST routes and WebSocket events.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ─── Enums ───────────────────────────────────────────────────────────────────

class AnalysisStatus(str, Enum):
    QUEUED = "queued"
    INGESTING = "ingesting"
    RESEARCHING = "researching"
    SCORING = "scoring"
    DELIBERATING = "deliberating"
    GENERATING_CAM = "generating_cam"
    COMPLETE = "complete"
    FAILED = "failed"


class Verdict(str, Enum):
    APPROVE = "APPROVE"
    CONDITIONAL_APPROVE = "CONDITIONAL_APPROVE"
    REJECT = "REJECT"
    ESCALATE_SENIOR = "ESCALATE_SENIOR"


class AgentLayer(str, Enum):
    FIVE_CS = "Five Cs Analysis"
    RESEARCH_SWARM = "Research Swarm"
    SPECIALIST = "Specialist Intelligence"
    DECISION = "Decision Committee"
    META = "Meta / Orchestration"


# ─── WebSocket Event Types ────────────────────────────────────────────────────

class WSEventType(str, Enum):
    AGENT_STARTED = "agent_started"
    AGENT_FINDING = "agent_finding"
    DEBATE_MESSAGE = "debate_message"
    SCORE_UPDATE = "score_update"
    CAM_READY = "cam_ready"
    ERROR = "error"


class WSEvent(BaseModel):
    """Real-time WebSocket event streamed to the React frontend."""
    event_type: WSEventType
    agent_name: str
    agent_layer: AgentLayer
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    data: Dict[str, Any] = Field(default_factory=dict)
    # data fields vary by event_type:
    # agent_finding: { finding, confidence, source_url, source_page }
    # debate_message: { side (optimist/pessimist/factchecker), message, evidence }
    # score_update: { five_cs_scores, overall_score, pd_estimate }
    # cam_ready: { cam_url, verdict, loan_amount, interest_rate }


# ─── REST Request/Response Models ────────────────────────────────────────────

class UploadResponse(BaseModel):
    """Returned after documents are uploaded."""
    analysis_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company_name: str
    uploaded_files: List[str]
    message: str = "Documents uploaded. Analysis queued."


class FiveCsScores(BaseModel):
    """Individual scores for each of the Five Cs (0-100)."""
    character: float = Field(ge=0, le=100)
    capacity: float = Field(ge=0, le=100)
    capital: float = Field(ge=0, le=100)
    collateral: float = Field(ge=0, le=100)
    conditions: float = Field(ge=0, le=100)

    @property
    def composite(self) -> float:
        weights = {"character": 0.25, "capacity": 0.30,
                   "capital": 0.20, "collateral": 0.15, "conditions": 0.10}
        return (
            self.character * weights["character"]
            + self.capacity * weights["capacity"]
            + self.capital * weights["capital"]
            + self.collateral * weights["collateral"]
            + self.conditions * weights["conditions"]
        )


class AgentFinding(BaseModel):
    """A single finding from any agent."""
    agent_name: str
    agent_layer: AgentLayer
    finding: str
    confidence: float = Field(ge=0.0, le=1.0)
    source_doc: Optional[str] = None
    source_page: Optional[int] = None
    source_url: Optional[str] = None
    risk_flag: bool = False


class AnalysisResult(BaseModel):
    """Complete analysis result returned via REST."""
    analysis_id: str
    company_name: str
    status: AnalysisStatus
    five_cs_scores: Optional[FiveCsScores] = None
    overall_score: Optional[float] = None
    probability_of_default: Optional[float] = None
    credit_grade: Optional[str] = None      # A+, A, BBB+, BB, B, CCC
    scoring_method: Optional[str] = None    # blended_ml_composite | composite_rule_based
    verdict: Optional[str] = None           # APPROVE | CONDITIONAL_APPROVE | REJECT | ESCALATE_SENIOR
    recommended_loan_amount_cr: Optional[float] = None      # in Crores
    recommended_interest_rate_pct: Optional[float] = None   # in %
    bias_detected: Optional[bool] = None
    key_findings: List[AgentFinding] = Field(default_factory=list)
    red_flags: List[AgentFinding] = Field(default_factory=list)
    judge_rationale: Optional[str] = None
    cam_docx_url: Optional[str] = None
    cam_pdf_url: Optional[str] = None
    error_detail: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
