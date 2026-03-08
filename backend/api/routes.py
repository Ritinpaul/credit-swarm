"""
REST API routes for Intelli-Credit.

Endpoints:
  POST /api/upload          → Upload company documents
  POST /api/analyze/{id}    → Trigger full analysis pipeline
  GET  /api/analysis/{id}   → Poll analysis status/results
  GET  /api/cam/{id}/docx   → Download CAM as Word
  GET  /api/cam/{id}/pdf    → Download CAM as PDF
  GET  /api/agents          → List all 16 agents with descriptions
"""
import uuid
import shutil
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from loguru import logger

from backend.core.config import settings
from backend.core.schemas import (
    AnalysisResult,
    AnalysisStatus,
    UploadResponse,
    AgentLayer,
)

router = APIRouter()

# In-memory store for demo (replace with DB in production)
_analysis_store: dict[str, AnalysisResult] = {}


# ─── Agent Catalogue ─────────────────────────────────────────────────────────

AGENT_CATALOGUE = [
    # Layer 1: Five Cs
    {"id": 1, "name": "Character Agent", "layer": AgentLayer.FIVE_CS,
     "description": "Evaluates promoter integrity, litigation history, DIN compliance"},
    {"id": 2, "name": "Capacity Agent", "layer": AgentLayer.FIVE_CS,
     "description": "Analyses repayment ability via DSCR, ICR, Revenue CAGR"},
    {"id": 3, "name": "Capital Agent", "layer": AgentLayer.FIVE_CS,
     "description": "Assesses D/E ratio, net worth, tangible net worth"},
    {"id": 4, "name": "Collateral Agent", "layer": AgentLayer.FIVE_CS,
     "description": "Values security offered: LTV ratio, asset coverage"},
    {"id": 5, "name": "Conditions Agent", "layer": AgentLayer.FIVE_CS,
     "description": "Monitors sector risk, RBI regulatory environment, macro indicators"},
    # Layer 2: Research Swarm
    {"id": 6, "name": "Optimist Agent", "layer": AgentLayer.RESEARCH_SWARM,
     "description": "Finds positive signals, growth opportunities, sector tailwinds"},
    {"id": 7, "name": "Pessimist Agent", "layer": AgentLayer.RESEARCH_SWARM,
     "description": "Hunts red flags, litigation, promoter fraud signals"},
    {"id": 8, "name": "Fact-Checker Agent", "layer": AgentLayer.RESEARCH_SWARM,
     "description": "Validates claims, detects hallucinations, scores confidence"},
    # Layer 3: Specialists
    {"id": 9, "name": "ESG Risk Agent", "layer": AgentLayer.SPECIALIST,
     "description": "Scans environmental violations, governance red flags, ESG scoring"},
    {"id": 10, "name": "AML/KYC Agent", "layer": AgentLayer.SPECIALIST,
     "description": "PEP checks, sanctions screening, shell company pattern detection"},
    {"id": 11, "name": "Forensic Accounting Agent", "layer": AgentLayer.SPECIALIST,
     "description": "Benford's Law, Beneish M-Score, Altman Z-Score fraud detection"},
    {"id": 12, "name": "Sector Stress Agent", "layer": AgentLayer.SPECIALIST,
     "description": "Sector NPA rates, RBI stress tests, peer comparison benchmarking"},
    # Layer 4: Decision Committee
    {"id": 13, "name": "Prosecutor Agent", "layer": AgentLayer.DECISION,
     "description": "Argues for rejection; cites every risk with source evidence"},
    {"id": 14, "name": "Defense Agent", "layer": AgentLayer.DECISION,
     "description": "Argues for approval; rebuts prosecutor; highlights strengths"},
    {"id": 15, "name": "Judge Agent", "layer": AgentLayer.DECISION,
     "description": "Impartial arbiter; produces final verdict + loan amount + rate"},
    # Layer 5: Meta
    {"id": 16, "name": "Constitutional Bias Auditor", "layer": AgentLayer.META,
     "description": "Reviews final decision for discriminatory bias; RBI FREE-AI compliance"},
]


# ─── Routes ──────────────────────────────────────────────────────────────────

@router.get("/agents", tags=["Agents"])
async def list_agents():
    """Return all 16 agents with their descriptions and layers."""
    return {"total": len(AGENT_CATALOGUE), "agents": AGENT_CATALOGUE}


@router.post("/upload", response_model=UploadResponse, tags=["Analysis"])
async def upload_documents(
    company_name: str = Form(...),
    files: List[UploadFile] = File(...),
):
    """
    Upload company documents (PDFs, Excel, etc.).
    Supports: annual reports, GST returns, ITRs, bank statements.
    Returns an analysis_id to be used for WebSocket streaming.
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

    # Create a placeholder analysis record
    _analysis_store[analysis_id] = AnalysisResult(
        analysis_id=analysis_id,
        company_name=company_name,
        status=AnalysisStatus.QUEUED,
    )

    logger.info(f"Upload complete | id={analysis_id} | files={saved_files}")
    return UploadResponse(
        analysis_id=analysis_id,
        company_name=company_name,
        uploaded_files=saved_files,
    )


@router.post("/analyze/{analysis_id}", tags=["Analysis"])
async def start_analysis(analysis_id: str):
    """
    Trigger the full 16-agent analysis pipeline for an analysis_id.
    Progress is streamed via WebSocket /ws/analysis/{analysis_id}.
    """
    if analysis_id not in _analysis_store:
        raise HTTPException(status_code=404, detail="Analysis ID not found")

    record = _analysis_store[analysis_id]
    if record.status not in (AnalysisStatus.QUEUED, AnalysisStatus.FAILED):
        return {"message": f"Analysis already in state: {record.status}"}

    # TODO (Phase 1-3): Invoke LangGraph orchestrator here
    # For Phase 0 skeleton, we return an accepted response
    _analysis_store[analysis_id].status = AnalysisStatus.INGESTING
    logger.info(f"Analysis triggered | id={analysis_id}")
    return {
        "message": "Analysis started. Connect to WebSocket for live updates.",
        "ws_url": f"/ws/analysis/{analysis_id}",
    }


@router.get("/analysis/{analysis_id}", response_model=AnalysisResult, tags=["Analysis"])
async def get_analysis(analysis_id: str):
    """Poll the current status and results of an analysis."""
    if analysis_id not in _analysis_store:
        raise HTTPException(status_code=404, detail="Analysis ID not found")
    return _analysis_store[analysis_id]


@router.get("/cam/{analysis_id}/docx", tags=["CAM"])
async def download_cam_docx(analysis_id: str):
    """Download the generated Credit Appraisal Memo as Word document."""
    path = settings.CAM_OUTPUT_DIR / f"{analysis_id}.docx"
    if not path.exists():
        raise HTTPException(status_code=404, detail="CAM not yet generated")
    return FileResponse(path, filename=f"CAM_{analysis_id}.docx")


@router.get("/cam/{analysis_id}/pdf", tags=["CAM"])
async def download_cam_pdf(analysis_id: str):
    """Download the generated Credit Appraisal Memo as PDF."""
    path = settings.CAM_OUTPUT_DIR / f"{analysis_id}.pdf"
    if not path.exists():
        raise HTTPException(status_code=404, detail="CAM not yet generated")
    return FileResponse(path, filename=f"CAM_{analysis_id}.pdf")
