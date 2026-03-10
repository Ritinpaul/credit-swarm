"""
Tests for Phase 5.2: Stress Testing & What-If Scenarios
"""
import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.api.main import app
from backend.api.routes import _analysis_store, _pipeline_states

client = TestClient(app)

def test_stress_testing_monte_carlo():
    """Verify Monte Carlo simulation correctly samples and applies penalties."""
    analysis_id = "test-stress-123"
    
    # Mock base state with typical values
    base_state = {
        "analysis_id": analysis_id,
        "company_name": "Acme Corp",
        "dscr": 1.5,
        "revenue_cagr": 12.0,
        "de_ratio": 1.5,
        "ltv_pct": 60.0,
        "character_score": 70,
        "capacity_score": 75,
        "capital_score": 70,
        "collateral_score": 70,
        "conditions_score": 70,
        "sector_score": 70,
        "esg_score": 70,
        "aml_critical_count": 0,
        "forensic_critical_count": 0,
        "aml_mandatory_review": False,
        "has_audit_qualification": False,
        "primary_insight_adjustment": 0.0,
        "benfords_result": {"result": "NORMAL", "deviation": 0.02}
    }
    
    # Store mocked state in backend maps explicitly to pass endpoint lookup
    _analysis_store[analysis_id] = {"status": "SUCCESS", "analysis_id": analysis_id}
    _pipeline_states[analysis_id] = base_state
    
    response = client.post(f"/api/stress/{analysis_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    
    res = data["results"]
    assert res["n_simulations"] == 1000
    assert "base_pd" in res
    assert "p95_pd" in res
    assert "prob_downgrade_pct" in res
    
    # p95 should generally be worse than base
    assert res["p95_pd"] >= res["base_pd"]

def test_whatif_scenarios():
    """Verify deterministic what-if scenarios are applied correctly."""
    analysis_id = "test-whatif-123"
    
    base_state = {
        "analysis_id": analysis_id,
        "company_name": "Acme Corp",
        "dscr": 1.5,
        "character_score": 80,
        "capacity_score": 80,
        "capital_score": 80,
        "collateral_score": 80,
        "conditions_score": 80,
        "sector_score": 70,
        "esg_score": 70,
        "aml_critical_count": 0,
        "forensic_critical_count": 0,
    }
    
    _analysis_store[analysis_id] = {"status": "SUCCESS", "analysis_id": analysis_id}
    _pipeline_states[analysis_id] = base_state
    
    response = client.post(f"/api/whatif/{analysis_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    
    scenarios = data["scenarios"]
    assert len(scenarios) == 4
    
    # Check "Severe Revenue Drop"
    rev_drop = next(s for s in scenarios if s["id"] == "severe_revenue_drop")
    assert rev_drop["score_delta"] < 0  # Should be negative because we reduced capacity
    assert rev_drop["new_pd"] > 0
    
    # Check "Collateral Haircut"
    haircut = next(s for s in scenarios if s["id"] == "collateral_haircut")
    assert haircut["score_delta"] < 0
