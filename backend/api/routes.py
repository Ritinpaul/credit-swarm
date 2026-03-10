"""
REST API routes for Intelli-Credit.

Endpoints:
  POST /api/upload          -> Upload company documents
  POST /api/analyze/{id}    -> Trigger full 16-agent analysis pipeline
  GET  /api/analysis/{id}   -> Poll analysis status/results
  GET  /api/agents          -> List all 16 agents with descriptions
  GET  /api/cam/{id}/docx   -> Download CAM as Word
  GET  /api/cam/{id}/pdf    -> Download CAM as PDF
"""
import asyncio
import uuid
import shutil
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from loguru import logger

from backend.core.config import settings
from backend.core.schemas import (
    AnalysisResult,
    AnalysisStatus,
    FiveCsScores,
    UploadResponse,
    AgentLayer,
)

router = APIRouter()

from backend.api.datastore import _analysis_store, _pipeline_states


# ─── Agent Catalogue ──────────────────────────────────────────────────────────
AGENT_CATALOGUE = [
    # Layer 1: Five Cs
    {"id": 1,  "name": "Character Agent",             "layer": AgentLayer.FIVE_CS,
     "description": "Evaluates promoter integrity, litigation history, CIBIL proxy"},
    {"id": 2,  "name": "Capacity Agent",              "layer": AgentLayer.FIVE_CS,
     "description": "Analyses repayment ability via DSCR, ICR, Revenue CAGR"},
    {"id": 3,  "name": "Capital Agent",               "layer": AgentLayer.FIVE_CS,
     "description": "Assesses D/E ratio, Tangible Net Worth, promoter contribution"},
    {"id": 4,  "name": "Collateral Agent",            "layer": AgentLayer.FIVE_CS,
     "description": "Values security offered: LTV ratio, SARFAESI enforceability"},
    {"id": 5,  "name": "Conditions Agent",            "layer": AgentLayer.FIVE_CS,
     "description": "Monitors sector NPA, RBI macro environment, regulatory risk"},
    # Layer 2: Research Swarm
    {"id": 6,  "name": "Optimist Agent",              "layer": AgentLayer.RESEARCH_SWARM,
     "description": "Finds positive signals, growth opportunities, sector tailwinds"},
    {"id": 7,  "name": "Pessimist Agent",             "layer": AgentLayer.RESEARCH_SWARM,
     "description": "Hunts red flags, adverse media, promoter fraud signals"},
    {"id": 8,  "name": "Fact-Checker Agent",          "layer": AgentLayer.RESEARCH_SWARM,
     "description": "Validates all claims, detects hallucinations, scores confidence"},
    # Layer 3: Specialists
    {"id": 9,  "name": "ESG Risk Agent",              "layer": AgentLayer.SPECIALIST,
     "description": "Scans environmental violations, governance red flags, ESG scoring"},
    {"id": 10, "name": "AML/KYC Agent",               "layer": AgentLayer.SPECIALIST,
     "description": "PEP checks, sanctions screening, shell company pattern detection"},
    {"id": 11, "name": "Forensic Accounting Agent",   "layer": AgentLayer.SPECIALIST,
     "description": "Benford's Law, Beneish M-Score, Altman Z-Score fraud detection"},
    {"id": 12, "name": "Sector Stress Agent",         "layer": AgentLayer.SPECIALIST,
     "description": "Sector NPA rates, RBI stress tests, peer comparison benchmarking"},
    {"id": 13, "name": "Entity Graph Builder",        "layer": AgentLayer.SPECIALIST,
     "description": "Knowledge graph of related entities, beneficial owners, phoenix links"},
    {"id": 14, "name": "Primary Insight Portal",      "layer": AgentLayer.SPECIALIST,
     "description": "Credit officer local intelligence adjustment (+/-30 pts)"},
    # Layer 4: Decision Committee
    {"id": 15, "name": "Prosecutor Agent",            "layer": AgentLayer.DECISION,
     "description": "Argues for rejection; cites every risk factor with source evidence"},
    {"id": 16, "name": "Defense Agent",               "layer": AgentLayer.DECISION,
     "description": "Argues for approval; rebuts prosecutor; proposes covenants"},
    {"id": 17, "name": "Judge Agent",                 "layer": AgentLayer.DECISION,
     "description": "Impartial arbiter: final verdict + loan amount + interest rate"},
    # Layer 5: Meta
    {"id": 18, "name": "Constitutional Bias Auditor", "layer": AgentLayer.META,
     "description": "Reviews final decision for discriminatory bias; RBI FREE-AI compliance"},
]


# ─── Background Pipeline Runner ───────────────────────────────────────────────

async def _run_pipeline(analysis_id: str, initial_state: dict) -> None:
    """
    Run the full 16-agent LangGraph pipeline in the background.
    Updates analysis store with live status, then final results.
    """
    from backend.agents.orchestrator import orchestrator
    from backend.core.schemas import FiveCsScores

    record = _analysis_store.get(analysis_id)
    if not record:
        return

    try:
        # ── Phase 1: Ingesting ────────────────────────────────────────────────
        _analysis_store[analysis_id].status = AnalysisStatus.INGESTING
        logger.info(f"[API] Pipeline started | id={analysis_id}")

        # ── Run the full LangGraph orchestrator ───────────────────────────────
        final_state = await orchestrator.ainvoke(initial_state)

        # ── Extract and store results ─────────────────────────────────────────
        scoring = final_state.get("scoring_result", {})
        risk    = final_state.get("risk_premium_result", {})

        five_cs_raw = scoring.get("five_cs_breakdown", {})
        five_cs = FiveCsScores(
            character  = five_cs_raw.get("character", 50),
            capacity   = five_cs_raw.get("capacity", 50),
            capital    = five_cs_raw.get("capital", 50),
            collateral = five_cs_raw.get("collateral", 50),
            conditions = five_cs_raw.get("conditions", 55),
        ) if five_cs_raw else None

        # Build CAM download URLs if files were generated
        cam_docx_url = f"/api/cam/{analysis_id}/docx" if final_state.get("cam_docx_path") else None
        cam_pdf_url  = f"/api/cam/{analysis_id}/pdf"  if final_state.get("cam_pdf_path") else None

        _analysis_store[analysis_id] = AnalysisResult(
            analysis_id=analysis_id,
            company_name=initial_state["company_name"],
            status=AnalysisStatus.COMPLETE,
            five_cs_scores=five_cs,
            overall_score=scoring.get("overall_score"),
            probability_of_default=scoring.get("probability_of_default"),
            credit_grade=scoring.get("credit_grade"),
            scoring_method=scoring.get("scoring_method"),
            verdict=final_state.get("verdict"),
            recommended_loan_amount_cr=final_state.get("recommended_loan_cr"),
            recommended_interest_rate_pct=final_state.get("recommended_rate_pct"),
            judge_rationale=final_state.get("judge_rationale"),
            bias_detected=final_state.get("bias_detected", False),
            cam_docx_url=cam_docx_url,
            cam_pdf_url=cam_pdf_url,
            completed_at=datetime.utcnow(),
        )

        logger.success(
            f"[API] Pipeline complete | id={analysis_id} | "
            f"verdict={final_state.get('verdict')} | "
            f"score={scoring.get('overall_score')}"
        )

    except Exception as e:
        logger.error(f"[API] Pipeline failed | id={analysis_id} | error={e}")
        _analysis_store[analysis_id] = AnalysisResult(
            analysis_id=analysis_id,
            company_name=initial_state.get("company_name", "Unknown"),
            status=AnalysisStatus.FAILED,
            error_detail=str(e),
        )


# ─── Routes ───────────────────────────────────────────────────────────────────

@router.get("/agents", tags=["Agents"])
async def list_agents():
    """Return catalogue of all 18 agents with their descriptions and layers."""
    return {"total": len(AGENT_CATALOGUE), "agents": AGENT_CATALOGUE}


@router.post("/upload", response_model=UploadResponse, tags=["Analysis"])
async def upload_documents(
    company_name: str = Form(...),
    sector:       str = Form(default=""),
    credit_officer_notes: str = Form(default=""),
    files: List[UploadFile] = File(...),
):
    """
    Upload company documents (PDFs, Excel, etc.).
    Supports: annual reports, GST returns, ITRs, bank statements.
    Returns an analysis_id to use for triggering analysis and WebSocket streaming.
    """
    analysis_id = str(uuid.uuid4())
    upload_path = settings.UPLOAD_DIR / analysis_id
    upload_path.mkdir(parents=True, exist_ok=True)

    saved_files = []
    for file in files:
        if not file.filename:
            continue
        dest = upload_path / file.filename
        with dest.open("wb") as f:
            shutil.copyfileobj(file.file, f)
        saved_files.append(file.filename)
        logger.info(f"Saved: {dest}")

    _analysis_store[analysis_id] = AnalysisResult(
        analysis_id=analysis_id,
        company_name=company_name,
        status=AnalysisStatus.QUEUED,
    )
    # Cache metadata for the pipeline run
    _analysis_store[f"{analysis_id}:meta"] = {  # type: ignore
        "company_name":         company_name,
        "sector":               sector,
        "credit_officer_notes": credit_officer_notes,
        "upload_dir":           str(upload_path),
        "session_id":           analysis_id,
        "analysis_id":          analysis_id,
    }

    logger.info(f"Upload complete | id={analysis_id} | files={saved_files}")
    return UploadResponse(
        analysis_id=analysis_id,
        company_name=company_name,
        uploaded_files=saved_files,
    )


@router.post("/analyze/{analysis_id}", tags=["Analysis"])
async def start_analysis(analysis_id: str, background_tasks: BackgroundTasks):
    """
    Trigger the full 18-agent analysis pipeline for an analysis_id.
    Runs asynchronously in the background.
    Progress is streamed via WebSocket /ws/analysis/{analysis_id}.
    Poll GET /api/analysis/{analysis_id} for final results.
    """
    if analysis_id not in _analysis_store:
        raise HTTPException(status_code=404, detail="Analysis ID not found. Upload documents first.")

    record = _analysis_store[analysis_id]
    if record.status not in (AnalysisStatus.QUEUED, AnalysisStatus.FAILED):
        return {
            "message": f"Analysis already in state: {record.status.value}",
            "analysis_id": analysis_id,
        }

    # Retrieve metadata saved at upload time
    meta = _analysis_store.get(f"{analysis_id}:meta", {})  # type: ignore
    initial_state = {
        "analysis_id":          analysis_id,
        "session_id":           analysis_id,
        "company_name":         meta.get("company_name", record.company_name),
        "sector":               meta.get("sector", ""),
        "credit_officer_notes": meta.get("credit_officer_notes", ""),
        "upload_dir":           meta.get("upload_dir", ""),
        # Initialize list fields so agents can safely append
        "optimist_findings":    [],
        "pessimist_findings":   [],
        "factchecked_findings": [],
        "verified_findings":    [],
        "aml_signals":          [],
        "forensic_findings":    [],
        "esg_findings":         [],
        "phoenix_companies":    [],
        "red_flags":            [],
    }

    _analysis_store[analysis_id].status = AnalysisStatus.INGESTING
    _pipeline_states[analysis_id] = initial_state
    background_tasks.add_task(_run_pipeline, analysis_id, initial_state)

    logger.info(f"Analysis launched | id={analysis_id} | company={record.company_name}")
    return {
        "message":      "Analysis started. Pipeline running asynchronously.",
        "analysis_id":  analysis_id,
        "company_name": record.company_name,
        "ws_url":       f"/ws/analysis/{analysis_id}",
        "poll_url":     f"/api/analysis/{analysis_id}",
    }


@router.get("/analysis/{analysis_id}", response_model=AnalysisResult, tags=["Analysis"])
async def get_analysis(analysis_id: str):
    """Poll the current status and results of an analysis run."""
    if analysis_id not in _analysis_store:
        raise HTTPException(status_code=404, detail="Analysis ID not found")
    return _analysis_store[analysis_id]


@router.get("/cam/{analysis_id}/docx", tags=["CAM"])
async def download_cam_docx(analysis_id: str):
    """Download the generated Credit Appraisal Memo as a Word document."""
    path = settings.CAM_OUTPUT_DIR / f"{analysis_id}.docx"
    if not path.exists():
        raise HTTPException(status_code=404, detail="CAM not yet generated. Wait for analysis to complete.")
    return FileResponse(path, filename=f"CAM_{analysis_id}.docx")


@router.get("/cam/{analysis_id}/pdf", tags=["CAM"])
async def download_cam_pdf(analysis_id: str):
    """Download the generated Credit Appraisal Memo as a PDF."""
    path = settings.CAM_OUTPUT_DIR / f"{analysis_id}.pdf"
    if not path.exists():
        raise HTTPException(status_code=404, detail="CAM not yet generated. Wait for analysis to complete.")
    return FileResponse(path, filename=f"CAM_{analysis_id}.pdf")


@router.post("/stress/{analysis_id}", tags=["Stress Testing"])
async def run_stress_test(analysis_id: str):
    """Run Monte Carlo simulation for cash flow stress test on existing analysis."""
    result = _analysis_store.get(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    if analysis_id not in _pipeline_states:
        raise HTTPException(status_code=400, detail="Pipeline state not found for analysis")
        
    from backend.scoring.stress_test import run_monte_carlo
    state = _pipeline_states[analysis_id]
    
    try:
        stress_res = run_monte_carlo(state)
        # Store back in state for CAM generator to pick up if requested later
        state["stress_test_result"] = stress_res
        return {"status": "success", "results": stress_res}
    except Exception as e:
        logger.error(f"[StressRoute] Failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/whatif/{analysis_id}", tags=["Stress Testing"])
async def run_whatif_scenarios(analysis_id: str):
    """Run predefined deterministic what-if scenarios."""
    result = _analysis_store.get(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="Analysis not found")
        
    if analysis_id not in _pipeline_states:
        raise HTTPException(status_code=400, detail="Pipeline state not found for analysis")
        
    from backend.scoring.whatif import run_all_whatif_scenarios
    state = _pipeline_states[analysis_id]
    
    try:
        whatif_res = run_all_whatif_scenarios(state)
        state["whatif_results"] = whatif_res
        return {"status": "success", "scenarios": whatif_res}
    except Exception as e:
        logger.error(f"[WhatIfRoute] Failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

