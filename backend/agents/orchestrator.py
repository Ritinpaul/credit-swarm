"""
LangGraph Orchestrator — Master State Machine for 16-Agent Pipeline.

Phase 2 fully wired:
  ingest_documents
  → research_swarm (Optimist + Pessimist + FactChecker sequential debate)
  → specialist_agents (ESG + AML/KYC + Forensic + Sector Stress + EntityGraph + PrimaryInsight)
  → [Phase 3] score_ensemble → decision_committee → constitutional_audit → generate_cam → END
"""
from __future__ import annotations
import asyncio
from typing import TypedDict, Any, List, Optional
from langgraph.graph import StateGraph, END
from loguru import logger

# ── Phase 2: Research Swarm ────────────────────────────────────────────────────
from backend.agents.research.optimist_agent        import OptimistAgent
from backend.agents.research.pessimist_agent       import PessimistAgent
from backend.agents.research.factchecker_agent     import FactCheckerAgent

# ── Phase 2: Specialist Agents ────────────────────────────────────────────────
from backend.agents.specialist.esg_risk_agent         import ESGRiskAgent
from backend.agents.specialist.aml_kyc_agent          import AMLKYCAgent
from backend.agents.specialist.forensic_accounting_agent import ForensicAccountingAgent
from backend.agents.specialist.sector_stress_agent    import SectorStressAgent
from backend.agents.specialist.entity_graph_builder   import EntityGraphBuilder
from backend.agents.specialist.primary_insight_portal import PrimaryInsightPortal


# ─── Credit State ─────────────────────────────────────────────────────────────
class CreditState(TypedDict, total=False):
    """Global state passed between all 16 agents in the pipeline."""
    # Identity
    analysis_id: str
    session_id: str
    company_name: str
    upload_dir: str
    sector: str
    credit_officer_notes: str

    # Phase 1 — Ingestion
    parsed_documents_text: str
    parsed_docs: dict
    gst_data: dict
    itr_data: dict
    bank_data: dict
    mca_data: dict

    # Phase 2.1 — Research Swarm
    optimist_findings: list
    optimist_done: bool
    pessimist_findings: list
    pessimist_done: bool
    factchecked_findings: list
    verified_findings: list
    hallucination_count: int
    factchecker_done: bool

    # Phase 2.3 — Specialist Agents
    esg_findings: list
    esg_score: int
    esg_done: bool

    aml_signals: list
    aml_critical_count: int
    aml_mandatory_review: bool
    aml_done: bool

    forensic_findings: list
    benfords_result: dict
    forensic_critical_count: int
    forensic_done: bool

    sector_analysis: dict
    sector_score: int
    sector_done: bool

    knowledge_graph_summary: dict
    knowledge_graph_cytoscape: dict
    phoenix_companies: list
    graph_builder_done: bool

    primary_insights: dict
    primary_insight_adjustment: int
    primary_insight_done: bool

    # Phase 3 — Scoring & Decision (placeholders, filled in Phase 3)
    five_cs_scores: Optional[dict]
    overall_score: Optional[float]
    probability_of_default: Optional[float]
    shap_values: Optional[dict]
    prosecution_brief: Optional[str]
    defense_brief: Optional[str]
    verdict: Optional[str]
    recommended_loan_cr: Optional[float]
    recommended_rate_pct: Optional[float]
    judge_rationale: Optional[str]
    bias_report: Optional[str]
    cam_docx_path: Optional[str]
    cam_pdf_path: Optional[str]

    # Aggregated red flags from all agents
    red_flags: list


# ─── Phase 1 Node (stub — Phase 1 ingestor files already built) ───────────────
async def node_ingest_documents(state: CreditState) -> dict:
    """Ingest all uploaded documents via existing Phase 1 pipeline."""
    from pathlib import Path
    import pdfplumber

    logger.info(f"[Ingestor] Reading docs for: {state.get('company_name', '?')}")
    upload_dir = state.get("upload_dir", "")
    text_parts = []

    if upload_dir:
        for pdf in Path(upload_dir).glob("**/*.pdf"):
            try:
                with pdfplumber.open(pdf) as doc:
                    for page in doc.pages[:40]:
                        t = page.extract_text()
                        if t:
                            text_parts.append(t)
            except Exception as e:
                logger.warning(f"[Ingestor] Could not read {pdf}: {e}")

    full_text = "\n".join(text_parts)[:15000]
    logger.info(f"[Ingestor] Extracted {len(full_text):,} chars from documents")
    return {"parsed_documents_text": full_text, "parsed_docs": {}}


# ─── Phase 2.1 — Research Swarm ───────────────────────────────────────────────
async def node_optimist(state: CreditState) -> dict:
    return await OptimistAgent().run(state)

async def node_pessimist(state: CreditState) -> dict:
    return await PessimistAgent().run(state)

async def node_factchecker(state: CreditState) -> dict:
    return await FactCheckerAgent().run(state)


# ─── Phase 2.3 — Specialist Agents ───────────────────────────────────────────
async def node_esg(state: CreditState) -> dict:
    return await ESGRiskAgent().run(state)

async def node_aml_kyc(state: CreditState) -> dict:
    return await AMLKYCAgent().run(state)

async def node_forensic(state: CreditState) -> dict:
    return await ForensicAccountingAgent().run(state)

async def node_sector_stress(state: CreditState) -> dict:
    return await SectorStressAgent().run(state)

async def node_entity_graph(state: CreditState) -> dict:
    return await EntityGraphBuilder().run(state)

async def node_primary_insight(state: CreditState) -> dict:
    return await PrimaryInsightPortal().run(state)


# ─── Phase 3 Stubs (to be filled in Phase 3) ─────────────────────────────────
async def node_character_agent(state: CreditState) -> dict:
    logger.info("[Character Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_capacity_agent(state: CreditState) -> dict:
    logger.info("[Capacity Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_capital_agent(state: CreditState) -> dict:
    logger.info("[Capital Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_collateral_agent(state: CreditState) -> dict:
    logger.info("[Collateral Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_conditions_agent(state: CreditState) -> dict:
    logger.info("[Conditions Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_score_ensemble(state: CreditState) -> dict:
    logger.info("[Scoring Engine] ▶ Starting... (Phase 3)")
    return {"overall_score": 65.0, "probability_of_default": 0.12}

async def node_prosecution(state: CreditState) -> dict:
    logger.info("[Prosecutor Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_defense(state: CreditState) -> dict:
    logger.info("[Defense Agent] ▶ Starting... (Phase 3)")
    return {}

async def node_judge(state: CreditState) -> dict:
    logger.info("[Judge Agent] ▶ Starting... (Phase 3)")
    return {"verdict": "CONDITIONAL_APPROVE"}

async def node_constitutional_audit(state: CreditState) -> dict:
    logger.info("[Constitutional Auditor] ▶ Starting... (Phase 3)")
    return {}

async def node_generate_cam(state: CreditState) -> dict:
    logger.info("[CAM Generator] ▶ Starting... (Phase 4)")
    return {}


# ─── Build the Graph ─────────────────────────────────────────────────────────
def build_orchestrator() -> StateGraph:
    """Compile the full 16-node LangGraph pipeline."""
    g = StateGraph(CreditState)

    # ── Nodes ────────────────────────────────────────────────────────────────
    g.add_node("ingest",            node_ingest_documents)

    # Five Cs (Phase 3 stubs)
    g.add_node("character",         node_character_agent)
    g.add_node("capacity",          node_capacity_agent)
    g.add_node("capital",           node_capital_agent)
    g.add_node("collateral",        node_collateral_agent)
    g.add_node("conditions",        node_conditions_agent)

    # Research Swarm (Phase 2.1 — LIVE)
    g.add_node("optimist",          node_optimist)
    g.add_node("pessimist",         node_pessimist)
    g.add_node("factchecker",       node_factchecker)

    # Specialist Agents (Phase 2.3 — LIVE)
    g.add_node("esg",               node_esg)
    g.add_node("aml_kyc",           node_aml_kyc)
    g.add_node("forensic",          node_forensic)
    g.add_node("sector_stress",     node_sector_stress)
    g.add_node("entity_graph",      node_entity_graph)
    g.add_node("primary_insight",   node_primary_insight)

    # Scoring & Decision Committee (Phase 3 stubs)
    g.add_node("scoring",           node_score_ensemble)
    g.add_node("prosecution",       node_prosecution)
    g.add_node("defense",           node_defense)
    g.add_node("judge",             node_judge)
    g.add_node("constitutional_audit", node_constitutional_audit)
    g.add_node("generate_cam",      node_generate_cam)

    # ── Edges ────────────────────────────────────────────────────────────────
    # Ingest → Five Cs
    g.add_edge("ingest",      "character")
    g.add_edge("character",   "capacity")
    g.add_edge("capacity",    "capital")
    g.add_edge("capital",     "collateral")
    g.add_edge("collateral",  "conditions")

    # Five Cs → Research Debate
    g.add_edge("conditions",  "optimist")
    g.add_edge("optimist",    "pessimist")
    g.add_edge("pessimist",   "factchecker")

    # Research → Specialist Layer
    g.add_edge("factchecker", "esg")
    g.add_edge("esg",         "aml_kyc")
    g.add_edge("aml_kyc",     "forensic")
    g.add_edge("forensic",    "sector_stress")
    g.add_edge("sector_stress", "entity_graph")
    g.add_edge("entity_graph",  "primary_insight")

    # Specialists → ML Scoring
    g.add_edge("primary_insight", "scoring")

    # Scoring → Decision Committee
    g.add_edge("scoring",    "prosecution")
    g.add_edge("prosecution","defense")
    g.add_edge("defense",    "judge")

    # Judge → Constitutional Audit → CAM → END
    g.add_edge("judge",               "constitutional_audit")
    g.add_edge("constitutional_audit","generate_cam")
    g.add_edge("generate_cam",        END)

    g.set_entry_point("ingest")
    return g.compile()


# Module-level compiled graph
orchestrator = build_orchestrator()
