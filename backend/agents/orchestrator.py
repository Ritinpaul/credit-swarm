"""
LangGraph Orchestrator — Master State Machine for 16-Agent Pipeline.

Phase 3.2 FULLY WIRED:
  ingest_documents
  → character → capacity → capital → collateral → conditions   (Five Cs — Phase 3.1)
  → optimist → pessimist → factchecker                         (Research Swarm — Phase 2.1)
  → esg → aml_kyc → forensic → sector_stress                  (Specialist Agents — Phase 2.3)
  → entity_graph → primary_insight
  → score_ensemble                                              (ML Scoring — Phase 3.2)
  → prosecution → defense → judge                              (Decision Committee — Phase 3.2)
  → constitutional_audit                                        (Meta Layer — Phase 3.2)
  → generate_cam → END
"""
from __future__ import annotations
import asyncio
from typing import TypedDict, Any, List, Optional, Dict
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

# ── Phase 3.1: Five Cs Agents ─────────────────────────────────────────────────
from backend.agents.five_cs.character_agent   import CharacterAgent
from backend.agents.five_cs.capacity_agent    import CapacityAgent
from backend.agents.five_cs.capital_agent     import CapitalAgent
from backend.agents.five_cs.collateral_agent  import CollateralAgent
from backend.agents.five_cs.conditions_agent  import ConditionsAgent

# ── Phase 3.2: Scoring & Decision Committee (LIVE) ───────────────────────────
from backend.scoring.scoring_engine  import score_best
from backend.scoring.risk_premium    import compute_risk_premium
from backend.agents.decision.prosecutor_agent      import ProsecutorAgent
from backend.agents.decision.defense_agent         import DefenseAgent
from backend.agents.decision.judge_agent           import JudgeAgent
from backend.agents.decision.constitutional_auditor import ConstitutionalAuditor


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

    # Phase 3.1 — Five Cs Scores
    character_score: Optional[int]
    character_detail: Optional[dict]
    capacity_score: Optional[int]
    capacity_detail: Optional[dict]
    capital_score: Optional[int]
    capital_detail: Optional[dict]
    collateral_score: Optional[int]
    collateral_detail: Optional[dict]
    conditions_score: Optional[int]
    conditions_detail: Optional[dict]

    # Financial ratios (from Five Cs)
    dscr: Optional[float]
    icr: Optional[float]
    de_ratio: Optional[float]
    tnw_cr: Optional[float]
    ltv_pct: Optional[float]
    revenue_cagr: Optional[float]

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

    # Phase 3.2 — Scoring
    scoring_result: Optional[dict]
    risk_premium_result: Optional[dict]
    overall_score: Optional[float]
    probability_of_default: Optional[float]
    credit_grade: Optional[str]
    recommended_rate_pct: Optional[float]
    recommended_loan_cr: Optional[float]
    pricing_rationale: Optional[str]

    # Phase 3.2 — Decision Committee
    prosecution_brief: Optional[str]
    prosecution_detail: Optional[dict]
    defense_brief: Optional[str]
    defense_detail: Optional[dict]
    proposed_conditions: Optional[list]
    verdict: Optional[str]
    judge_rationale: Optional[str]
    judge_detail: Optional[dict]
    loan_covenants: Optional[list]
    mandatory_conditions: Optional[list]

    # Phase 3.2 — Constitutional Audit
    bias_report: Optional[str]
    constitutional_detail: Optional[dict]
    bias_detected: Optional[bool]

    # CAM paths
    cam_docx_path: Optional[str]
    cam_pdf_path: Optional[str]

    # Aggregated red flags from all agents
    red_flags: list


# ─── Phase 1 Node ─────────────────────────────────────────────────────────────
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


# ─── Phase 3.1 — Five Cs Nodes (LIVE) ────────────────────────────────────────
async def node_character_agent(state: CreditState) -> dict:
    logger.info("[Character Agent] ▶ Starting...")
    return await CharacterAgent(state.get("analysis_id")).execute(state)

async def node_capacity_agent(state: CreditState) -> dict:
    logger.info("[Capacity Agent] ▶ Starting...")
    return await CapacityAgent(state.get("analysis_id")).execute(state)

async def node_capital_agent(state: CreditState) -> dict:
    logger.info("[Capital Agent] ▶ Starting...")
    return await CapitalAgent(state.get("analysis_id")).execute(state)

async def node_collateral_agent(state: CreditState) -> dict:
    logger.info("[Collateral Agent] ▶ Starting...")
    return await CollateralAgent(state.get("analysis_id")).execute(state)

async def node_conditions_agent(state: CreditState) -> dict:
    logger.info("[Conditions Agent] ▶ Starting...")
    return await ConditionsAgent(state.get("analysis_id")).execute(state)


# ─── Phase 2.1 — Research Swarm ───────────────────────────────────────────────
async def node_optimist(state: CreditState) -> dict:
    return await OptimistAgent(state.get("analysis_id")).execute(state)

async def node_pessimist(state: CreditState) -> dict:
    return await PessimistAgent(state.get("analysis_id")).execute(state)

async def node_factchecker(state: CreditState) -> dict:
    return await FactCheckerAgent(state.get("analysis_id")).execute(state)


# ─── Phase 2.3 — Specialist Agents ───────────────────────────────────────────
async def node_esg(state: CreditState) -> dict:
    return await ESGRiskAgent(state.get("analysis_id")).execute(state)

async def node_aml_kyc(state: CreditState) -> dict:
    return await AMLKYCAgent(state.get("analysis_id")).execute(state)

async def node_forensic(state: CreditState) -> dict:
    return await ForensicAccountingAgent(state.get("analysis_id")).execute(state)

async def node_sector_stress(state: CreditState) -> dict:
    return await SectorStressAgent(state.get("analysis_id")).execute(state)

async def node_entity_graph(state: CreditState) -> dict:
    return await EntityGraphBuilder(state.get("analysis_id")).execute(state)

async def node_primary_insight(state: CreditState) -> dict:
    return await PrimaryInsightPortal(state.get("analysis_id")).execute(state)

# ─── Phase 3.2 — ML Scoring Engine (LIVE) ────────────────────────────────────
async def node_score_ensemble(state: CreditState) -> dict:
    """Compute best-available credit score (ML ensemble if trained, else composite) + risk premium pricing."""
    logger.info("[Scoring Engine] ▶ Computing credit score...")

    scoring_result      = score_best(state)   # ML+composite blend or pure composite
    risk_premium_result = compute_risk_premium(scoring_result, state)

    overall_score = scoring_result["overall_score"]
    pd_val        = scoring_result["probability_of_default"]
    grade         = scoring_result["credit_grade"]
    rate          = risk_premium_result["recommended_rate_pct"]
    method        = scoring_result.get("scoring_method", "composite_rule_based")

    logger.success(
        f"[Scoring Engine] Score={overall_score} | PD={pd_val:.2%} | "
        f"Grade={grade} | Rate={rate}% | Method={method}"
    )

    return {
        "scoring_result":       scoring_result,
        "risk_premium_result":  risk_premium_result,
        "overall_score":        overall_score,
        "probability_of_default": pd_val,
        "credit_grade":         grade,
        "recommended_rate_pct": rate,
        "recommended_loan_cr":  risk_premium_result.get("max_loan_cr"),
        "pricing_rationale":    risk_premium_result.get("pricing_rationale", ""),
    }


# ─── Phase 3.2 — Decision Committee (LIVE) ───────────────────────────────────
async def node_prosecution(state: CreditState) -> dict:
    logger.info("[Prosecution] ▶ Building rejection case...")
    return await ProsecutorAgent(state.get("analysis_id")).execute(state)

async def node_defense(state: CreditState) -> dict:
    logger.info("[Defense] ▶ Building approval case...")
    return await DefenseAgent(state.get("analysis_id")).execute(state)

async def node_judge(state: CreditState) -> dict:
    logger.info("[Judge] ▶ Rendering verdict...")
    return await JudgeAgent(state.get("analysis_id")).execute(state)

async def node_constitutional_audit(state: CreditState) -> dict:
    logger.info("[ConstitutionalAudit] ▶ Auditing for bias...")
    return await ConstitutionalAuditor(state.get("analysis_id")).execute(state)


# ─── Phase 4 — CAM Generator (LIVE) ──────────────────────────────────────────
async def node_generate_cam(state: CreditState) -> dict:
    """Generate Credit Appraisal Memo as professional DOCX + PDF documents."""
    logger.info("[CAM Generator] ▶ Building CAM documents (DOCX + PDF)...")

    from backend.cam.cam_generator import generate_cam_docx
    from backend.cam.pdf_converter import generate_cam_pdf
    from backend.core.config import settings

    analysis_id = state.get("analysis_id", "unknown")
    output_dir = settings.CAM_OUTPUT_DIR

    try:
        docx_path = generate_cam_docx(state, output_dir)
        pdf_path  = generate_cam_pdf(state, output_dir)

        logger.success(
            f"[CAM Generator] Documents saved | "
            f"DOCX={docx_path.name} | PDF={pdf_path.name} | "
            f"Verdict={state.get('verdict', 'N/A')}"
        )

        return {
            "cam_docx_path": str(docx_path),
            "cam_pdf_path":  str(pdf_path),
        }

    except Exception as e:
        logger.error(f"[CAM Generator] Failed to generate CAM: {e}")
        return {
            "cam_docx_path": None,
            "cam_pdf_path":  None,
        }


# ─── Build the Graph ─────────────────────────────────────────────────────────
def build_orchestrator() -> StateGraph:
    """Compile the full 16-node LangGraph pipeline."""
    g = StateGraph(CreditState)

    # ── Nodes ────────────────────────────────────────────────────────────────
    g.add_node("ingest",              node_ingest_documents)

    # Phase 3.1: Five Cs (LIVE)
    g.add_node("character",           node_character_agent)
    g.add_node("capacity",            node_capacity_agent)
    g.add_node("capital",             node_capital_agent)
    g.add_node("collateral",          node_collateral_agent)
    g.add_node("conditions",          node_conditions_agent)

    # Phase 2.1: Research Swarm (LIVE)
    g.add_node("optimist",            node_optimist)
    g.add_node("pessimist",           node_pessimist)
    g.add_node("factchecker",         node_factchecker)

    # Phase 2.3: Specialist Agents (LIVE)
    g.add_node("esg",                 node_esg)
    g.add_node("aml_kyc",             node_aml_kyc)
    g.add_node("forensic",            node_forensic)
    g.add_node("sector_stress",       node_sector_stress)
    g.add_node("entity_graph",        node_entity_graph)
    g.add_node("primary_insight",     node_primary_insight)

    # Phase 3.2: Scoring & Decision Committee (LIVE)
    g.add_node("scoring",             node_score_ensemble)
    g.add_node("prosecution",         node_prosecution)
    g.add_node("defense",             node_defense)
    g.add_node("judge",               node_judge)
    g.add_node("constitutional_audit",node_constitutional_audit)

    # Phase 4: CAM Generator
    g.add_node("generate_cam",        node_generate_cam)

    # ── Edges ────────────────────────────────────────────────────────────────
    # Ingest → Five Cs (sequential — each feeds next)
    g.add_edge("ingest",      "character")
    g.add_edge("character",   "capacity")
    g.add_edge("capacity",    "capital")
    g.add_edge("capital",     "collateral")
    g.add_edge("collateral",  "conditions")

    # Five Cs → Research Debate (research uses Five Cs context)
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

    # Scoring → Decision Committee (adversarial debate)
    g.add_edge("scoring",     "prosecution")
    g.add_edge("prosecution", "defense")
    g.add_edge("defense",     "judge")

    # Judge → Constitutional Audit → CAM → END
    g.add_edge("judge",                "constitutional_audit")
    g.add_edge("constitutional_audit", "generate_cam")
    g.add_edge("generate_cam",         END)

    g.set_entry_point("ingest")
    return g.compile()


# Module-level compiled graph
orchestrator = build_orchestrator()
