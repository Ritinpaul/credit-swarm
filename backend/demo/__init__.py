"""
Demo Scenario Runner — fast-path execution that skips LLM calls.
Uses pre-baked state → scoring engine → risk premium → CAM generator directly.
"""
import asyncio
from datetime import datetime
from fastapi import APIRouter, HTTPException, BackgroundTasks
from loguru import logger

from backend.demo.scenarios import get_demo_scenarios, create_demo_state
from backend.core.schemas import AnalysisResult, AnalysisStatus, FiveCsScores, AgentLayer
from backend.api.datastore import _analysis_store, _pipeline_states
from backend.api.ws import emit_event

router = APIRouter(prefix="/api/demo", tags=["Demo Scenarios"])


@router.get("/scenarios")
async def list_scenarios():
    """List available demo scenarios."""
    return {"scenarios": get_demo_scenarios()}


@router.post("/run/{scenario_key}")
async def run_scenario(scenario_key: str, background_tasks: BackgroundTasks):
    """
    Run a demo scenario using a fast-path that skips LLM agents.
    State is pre-built; we only run scoring → risk premium → CAM.
    Returns immediately with analysis_id; execution happens in background.
    """
    try:
        initial_state = create_demo_state(scenario_key)
        analysis_id = initial_state["analysis_id"]

        # Register in store immediately
        _analysis_store[analysis_id] = AnalysisResult(
            analysis_id=analysis_id,
            company_name=initial_state["company_name"],
            status=AnalysisStatus.INGESTING,
        )
        _pipeline_states[analysis_id] = initial_state

        background_tasks.add_task(_run_demo_fast_path, analysis_id, initial_state)

        return {
            "message": "Demo scenario started",
            "analysis_id": analysis_id,
            "scenario": scenario_key,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to launch demo: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to start demo: {e}")


async def _run_demo_fast_path(analysis_id: str, state: dict):
    """
    Fast-path demo execution:
    Simulates agent progress for UI reactivity, then runs scoring & CAM.
    """
    from backend.scoring.scoring_engine import score_best
    from backend.scoring.risk_premium import compute_risk_premium
    from backend.core.config import settings
    from backend.cam.cam_generator import generate_cam_docx
    from backend.cam.pdf_converter import generate_cam_pdf

    try:
        logger.info(f"[DemoFastPath] Starting demo pipeline | id={analysis_id}")
        
        # 1. Simulate Ingestion phase
        await asyncio.sleep(0.5)
        await emit_event(analysis_id, "agent_started", "Ingestor", AgentLayer.META, {"status": "complete"})
        
        # 2. Simulate 5Cs and Specialists (quickly)
        _analysis_store[analysis_id].status = AnalysisStatus.RESEARCHING
        for agent_name in ["Character Agent", "Capacity Agent", "Capital Agent", "AML/KYC Agent"]:
            await emit_event(analysis_id, "agent_started", agent_name, AgentLayer.FIVE_CS, {"status": "running"})
            await asyncio.sleep(0.3)
            await emit_event(analysis_id, "agent_started", agent_name, AgentLayer.FIVE_CS, {"status": "complete"})

        # 3. Actual Scoring
        _analysis_store[analysis_id].status = AnalysisStatus.SCORING
        scoring = score_best(state)
        risk    = compute_risk_premium(scoring, state)

        overall_score = scoring["overall_score"]
        grade         = scoring["credit_grade"]
        pd_val        = scoring["probability_of_default"]
        rate          = risk["recommended_rate_pct"]

        logger.info(f"[DemoFastPath] Score={overall_score} | Grade={grade} | PD={pd_val:.2%} | Rate={rate}%")

        # 4. Verdict logic
        if overall_score >= 75:
            verdict         = "APPROVE"
            rationale       = f"Strong financials with grade {grade}. DSCR={state.get('dscr',0):.2f}x, D/E={state.get('de_ratio',0):.1f}x."
        elif overall_score >= 60:
            verdict         = "CONDITIONAL_APPROVE"
            rationale       = f"Moderate profile with grade {grade}. Approval subject to additional collateral and quarterly monitoring covenants."
        else:
            verdict         = "REJECT"
            rationale       = f"High-risk profile (grade {grade}, PD={pd_val:.2%}). AML concerns and poor DSCR make credit unviable."

        # Emit score update for UI radar
        await emit_event(analysis_id, "score_update", "Scoring Engine", AgentLayer.META, {
            "overall_score": overall_score,
            "credit_grade": grade,
        })

        # 5. Compose final state for CAM
        final_state = {
            **state,
            "scoring_result":          scoring,
            "risk_premium_result":     risk,
            "overall_score":           overall_score,
            "probability_of_default":  pd_val,
            "credit_grade":            grade,
            "recommended_rate_pct":    rate,
            "recommended_loan_cr":     risk.get("max_loan_cr"),
            "verdict":                 verdict,
            "judge_rationale":         rationale,
            "bias_detected":           False,
            "bias_report":             "Constitutional audit passed — no discriminatory bias detected in demo scenario.",
            "five_cs_breakdown": {
                "character":   state.get("character_score", 70),
                "capacity":    state.get("capacity_score", 70),
                "capital":     state.get("capital_score", 70),
                "collateral":  state.get("collateral_score", 70),
                "conditions":  state.get("conditions_score", 70),
            },
        }
        _pipeline_states[analysis_id] = final_state

        # 6. Generate CAM
        _analysis_store[analysis_id].status = AnalysisStatus.GENERATING_CAM
        output_dir = settings.CAM_OUTPUT_DIR
        output_dir.mkdir(parents=True, exist_ok=True)
        docx_path = generate_cam_docx(final_state, output_dir)
        pdf_path  = generate_cam_pdf(final_state, output_dir)
        
        # 7. Finalize
        five_cs = FiveCsScores(
            character  = state.get("character_score", 70),
            capacity   = state.get("capacity_score", 70),
            capital    = state.get("capital_score", 70),
            collateral = state.get("collateral_score", 70),
            conditions = state.get("conditions_score", 70),
        )

        _analysis_store[analysis_id] = AnalysisResult(
            analysis_id              = analysis_id,
            company_name             = state["company_name"],
            status                   = AnalysisStatus.COMPLETE,
            five_cs_scores           = five_cs,
            overall_score            = overall_score,
            probability_of_default   = pd_val,
            credit_grade             = grade,
            scoring_method           = scoring.get("scoring_method", "composite_rule_based"),
            verdict                  = verdict,
            recommended_loan_amount_cr   = risk.get("max_loan_cr"),
            recommended_interest_rate_pct = rate,
            judge_rationale          = rationale,
            bias_detected            = False,
            cam_docx_url             = f"/api/cam/{analysis_id}/docx",
            cam_pdf_url              = f"/api/cam/{analysis_id}/pdf",
            completed_at             = datetime.utcnow(),
        )
        
        await emit_event(analysis_id, "cam_ready", "CAM Generator", AgentLayer.META, {
            "verdict": verdict,
            "docx_url": f"/api/cam/{analysis_id}/docx",
            "pdf_url": f"/api/cam/{analysis_id}/pdf",
        })
        
        logger.success(f"[DemoFastPath] Complete | id={analysis_id} | verdict={verdict}")

    except Exception as e:
        logger.error(f"[DemoFastPath] Failed | id={analysis_id} | error={e}", exc_info=True)
        _analysis_store[analysis_id].status = AnalysisStatus.FAILED
        _analysis_store[analysis_id].error_detail = str(e)
        await emit_event(analysis_id, "error", "System", AgentLayer.META, {"error": str(e)})
