"""
LangGraph Orchestrator — Master State Machine for 16-Agent Pipeline.

Phase 0 skeleton: establishes the full graph structure with placeholder nodes.
Each node will be filled in during Phase 1–3 with real agent logic.

Flow:
  ingest_documents → [five_cs_agents (parallel)] → [research_swarm] →
  [specialist_agents (parallel)] → score_ensemble → [credit_committee] →
  constitutional_audit → generate_cam → END
"""
from __future__ import annotations

from typing import TypedDict, Any, List, Optional
from langgraph.graph import StateGraph, END
from loguru import logger

from backend.core.schemas import FiveCsScores, AgentFinding, Verdict
from backend.api.ws import emit_event


# ─── State Definition ────────────────────────────────────────────────────────

class CreditState(TypedDict):
    """
    Global state passed between all 16 agents.
    LangGraph nodes READ from and WRITE to this dict.
    """
    analysis_id: str
    company_name: str
    upload_dir: str

    # Parsed document data (filled by Phase 1 ingestor)
    parsed_docs: dict[str, Any]
    gst_data: dict[str, Any]
    itr_data: dict[str, Any]
    bank_data: dict[str, Any]

    # Five Cs scores (filled by Layer 1 agents)
    five_cs_scores: Optional[FiveCsScores]
    five_cs_findings: List[AgentFinding]

    # Research findings (filled by Layer 2 agents)
    optimist_findings: List[AgentFinding]
    pessimist_findings: List[AgentFinding]
    verified_findings: List[AgentFinding]

    # Specialist findings (filled by Layer 3 agents)
    esg_findings: List[AgentFinding]
    aml_findings: List[AgentFinding]
    forensic_findings: List[AgentFinding]
    sector_findings: List[AgentFinding]

    # ML scoring output
    overall_score: Optional[float]
    probability_of_default: Optional[float]
    shap_values: Optional[dict]

    # Decision committee output (Layer 4)
    prosecution_brief: Optional[str]
    defense_brief: Optional[str]
    verdict: Optional[Verdict]
    recommended_loan_cr: Optional[float]
    recommended_rate_pct: Optional[float]
    judge_rationale: Optional[str]

    # Bias audit (Layer 5)
    bias_report: Optional[str]
    bias_flags: List[str]

    # CAM output
    cam_docx_path: Optional[str]
    cam_pdf_path: Optional[str]

    # All red flags aggregated from all agents
    red_flags: List[AgentFinding]


# ─── Placeholder Nodes ───────────────────────────────────────────────────────
# These will be replaced by real implementations in Phase 1–3

async def node_ingest_documents(state: CreditState) -> CreditState:
    """Phase 1: Parse all uploaded documents via Docling + OCR."""
    logger.info(f"[Ingestor] Starting | analysis_id={state['analysis_id']}")
    # TODO: Phase 1 implementation
    return {**state, "parsed_docs": {}, "gst_data": {}, "itr_data": {}, "bank_data": {}}


async def node_character_agent(state: CreditState) -> CreditState:
    """Agent 1: Character — promoter integrity + litigation."""
    logger.info("[Character Agent] ▶ Starting...")
    # TODO: Phase 3 implementation
    return state


async def node_capacity_agent(state: CreditState) -> CreditState:
    """Agent 2: Capacity — DSCR, ICR, revenue trend."""
    logger.info("[Capacity Agent] ▶ Starting...")
    return state


async def node_capital_agent(state: CreditState) -> CreditState:
    """Agent 3: Capital — D/E, net worth."""
    logger.info("[Capital Agent] ▶ Starting...")
    return state


async def node_collateral_agent(state: CreditState) -> CreditState:
    """Agent 4: Collateral — asset coverage, LTV."""
    logger.info("[Collateral Agent] ▶ Starting...")
    return state


async def node_conditions_agent(state: CreditState) -> CreditState:
    """Agent 5: Conditions — sector risk, macro environment."""
    logger.info("[Conditions Agent] ▶ Starting...")
    return state


async def node_research_swarm(state: CreditState) -> CreditState:
    """Agents 6-8: Optimist + Pessimist + Fact-Checker debate."""
    logger.info("[Research Swarm] ▶ Debate starting...")
    # TODO: Phase 2 implementation
    return state


async def node_esg_agent(state: CreditState) -> CreditState:
    """Agent 9: ESG Risk — environmental, social, governance."""
    logger.info("[ESG Agent] ▶ Starting...")
    return state


async def node_aml_kyc_agent(state: CreditState) -> CreditState:
    """Agent 10: AML/KYC — PEP, sanctions, shell companies."""
    logger.info("[AML/KYC Agent] ▶ Starting...")
    return state


async def node_forensic_agent(state: CreditState) -> CreditState:
    """Agent 11: Forensic Accounting — Benford's Law, Beneish M-Score."""
    logger.info("[Forensic Agent] ▶ Starting...")
    return state


async def node_sector_stress_agent(state: CreditState) -> CreditState:
    """Agent 12: Sector Stress — NPA rates, peer comparison."""
    logger.info("[Sector Stress Agent] ▶ Starting...")
    return state


async def node_score_ensemble(state: CreditState) -> CreditState:
    """XGBoost + LightGBM ensemble scoring with SHAP explainability."""
    logger.info("[Scoring Engine] ▶ Computing PD and risk premium...")
    # TODO: Phase 3 implementation
    return state


async def node_prosecution(state: CreditState) -> CreditState:
    """Agent 13: Prosecutor — argues for rejection."""
    logger.info("[Prosecutor Agent] ▶ Building rejection brief...")
    return state


async def node_defense(state: CreditState) -> CreditState:
    """Agent 14: Defense — argues for approval."""
    logger.info("[Defense Agent] ▶ Building approval brief...")
    return state


async def node_judge(state: CreditState) -> CreditState:
    """Agent 15: Judge — final verdict + loan amount + rate."""
    logger.info("[Judge Agent] ▶ Deliberating...")
    return state


async def node_constitutional_audit(state: CreditState) -> CreditState:
    """Agent 16: Constitutional Bias Auditor — RBI FREE-AI compliance."""
    logger.info("[Constitutional Auditor] ▶ Checking for bias...")
    return state


async def node_generate_cam(state: CreditState) -> CreditState:
    """Generate Word + PDF Credit Appraisal Memo."""
    logger.info("[CAM Generator] ▶ Generating CAM...")
    # TODO: Phase 4 implementation
    return state


# ─── Build the Graph ─────────────────────────────────────────────────────────

def build_orchestrator() -> StateGraph:
    """
    Construct the full 16-agent LangGraph state machine.
    Returns the compiled graph ready to invoke.
    """
    graph = StateGraph(CreditState)

    # Add all nodes
    graph.add_node("ingest", node_ingest_documents)
    graph.add_node("character", node_character_agent)
    graph.add_node("capacity", node_capacity_agent)
    graph.add_node("capital", node_capital_agent)
    graph.add_node("collateral", node_collateral_agent)
    graph.add_node("conditions", node_conditions_agent)
    graph.add_node("research_swarm", node_research_swarm)
    graph.add_node("esg", node_esg_agent)
    graph.add_node("aml_kyc", node_aml_kyc_agent)
    graph.add_node("forensic", node_forensic_agent)
    graph.add_node("sector_stress", node_sector_stress_agent)
    graph.add_node("scoring", node_score_ensemble)
    graph.add_node("prosecution", node_prosecution)
    graph.add_node("defense", node_defense)
    graph.add_node("judge", node_judge)
    graph.add_node("constitutional_audit", node_constitutional_audit)
    graph.add_node("generate_cam", node_generate_cam)

    # ── Edge definitions ──────────────────────────────────────────────────
    # Ingest → Five Cs (sequential for now; parallel possible with Send())
    graph.add_edge("ingest", "character")
    graph.add_edge("character", "capacity")
    graph.add_edge("capacity", "capital")
    graph.add_edge("capital", "collateral")
    graph.add_edge("collateral", "conditions")

    # Five Cs done → Research Swarm
    graph.add_edge("conditions", "research_swarm")

    # Research → Specialists (sequential; can parallelise with Send())
    graph.add_edge("research_swarm", "esg")
    graph.add_edge("esg", "aml_kyc")
    graph.add_edge("aml_kyc", "forensic")
    graph.add_edge("forensic", "sector_stress")

    # Specialists → ML Scoring
    graph.add_edge("sector_stress", "scoring")

    # Scoring → Decision Committee
    graph.add_edge("scoring", "prosecution")
    graph.add_edge("prosecution", "defense")
    graph.add_edge("defense", "judge")

    # Judge → Constitutional Audit → CAM → END
    graph.add_edge("judge", "constitutional_audit")
    graph.add_edge("constitutional_audit", "generate_cam")
    graph.add_edge("generate_cam", END)

    # Entry point
    graph.set_entry_point("ingest")

    return graph.compile()


# Module-level compiled graph instance
orchestrator = build_orchestrator()
