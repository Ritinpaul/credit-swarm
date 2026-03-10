"""
Tests for Phase 5.1: Demo Scenarios
Verifies that pre-baked scenarios generate the expected complete state and correct routing.
"""
import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.api.main import app
from backend.demo.scenarios import get_demo_scenarios, create_demo_state

client = TestClient(app)

def test_list_scenarios():
    """Verify the scenarios endpoint returns the 3 predefined scenarios."""
    response = client.get("/api/demo/scenarios")
    assert response.status_code == 200
    data = response.json()
    assert "scenarios" in data
    scenarios = data["scenarios"]
    assert len(scenarios) == 3
    
    keys = [s["key"] for s in scenarios]
    assert "A" in keys
    assert "B" in keys
    assert "C" in keys

def test_create_demo_state():
    """Verify state injection constructs a valid CreditState with overrides."""
    state_a = create_demo_state("A")
    assert state_a["company_name"] == "Titan Composites Ltd"
    assert state_a["character_score"] == 85
    assert "demo-scenario_a-" in state_a["analysis_id"]

    state_b = create_demo_state("B")
    assert state_b["company_name"] == "Shree Textiles Pvt Ltd"
    assert len(state_b["phoenix_companies"]) > 0

    state_c = create_demo_state("C")
    assert state_c["company_name"] == "Metro Agri Export Ltd"
    assert state_c["dscr"] == 1.45

def test_run_scenario_endpoint():
    """Verify the endpoint starts a background task and returns the analysis ID."""
    response = client.post("/api/demo/run/A")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Demo scenario started"
    assert "analysis_id" in data
    assert "demo-scenario_a-" in data["analysis_id"]

def test_invalid_scenario_key():
    """Verify an invalid key throws a 400 error."""
    response = client.post("/api/demo/run/XYZ")
    assert response.status_code == 400
    assert "Unknown scenario" in response.json()["detail"]
