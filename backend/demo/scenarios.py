import uuid

# Pre-baked Demo Scenarios for Intelli-Credit
# These allow full pipeline dry-runs without hitting LLM endpoints.

DEMO_SCENARIOS = {
    "A": {
        "id": "scenario_a",
        "name": "Company A (Titan Composites) - APPROVE",
        "description": "Strong A-grade corporate with clean history and solid financials. Auto-approve path.",
        "color": "green",
        "state_override": {
            "company_name": "Titan Composites Ltd",
            "sector": "Manufacturing",
            "character_score": 85,
            "capacity_score": 82,
            "capital_score": 75,
            "collateral_score": 80,
            "conditions_score": 78,
            "dscr": 2.4,
            "icr": 5.2,
            "de_ratio": 1.1,
            "tnw_cr": 120.0,
            "ltv_pct": 55.0,
            "revenue": 450.0,
            "revenue_cagr": 15.0,
            "ebitda_margin_pct": 18.0,
            "esg_score": 78,
            "sector_score": 70,
            "aml_critical_count": 0,
            "forensic_critical_count": 0,
            "hallucination_count": 0,
            "phoenix_companies": [],
            "aml_mandatory_review": False,
            "primary_insight_adjustment": 5.0,
            "has_audit_qualification": False,
            "benfords_result": {"result": "NORMAL", "deviation": 0.01},
        }
    },
    "B": {
        "id": "scenario_b",
        "name": "Company B (Shree Textiles) - REJECT",
        "description": "High-risk profile with circular trading flags, AML alerts, and poor DSCR. Auto-reject path.",
        "color": "red",
        "state_override": {
            "company_name": "Shree Textiles Pvt Ltd",
            "sector": "Textiles",
            "character_score": 35,
            "capacity_score": 40,
            "capital_score": 30,
            "collateral_score": 45,
            "conditions_score": 40,
            "dscr": 0.8,
            "icr": 1.1,
            "de_ratio": 4.5,
            "tnw_cr": -5.0,
            "ltv_pct": 95.0,
            "revenue": 85.0,
            "revenue_cagr": -5.0,
            "ebitda_margin_pct": 4.0,
            "esg_score": 40,
            "sector_score": 35,
            "aml_critical_count": 2,
            "forensic_critical_count": 3,
            "hallucination_count": 0,
            "phoenix_companies": [{"name": "Shree Trading Ltd", "overlap": 3}],
            "aml_mandatory_review": True,
            "primary_insight_adjustment": -15.0,
            "has_audit_qualification": True,
            "benfords_result": {"result": "SUSPICIOUS", "deviation": 0.12},
        }
    },
    "C": {
        "id": "scenario_c",
        "name": "Company C (Metro Agri) - CONDITIONAL",
        "description": "Moderate leverage but strong promoter record. Conditional approval path with strict covenants.",
        "color": "amber",
        "state_override": {
            "company_name": "Metro Agri Export Ltd",
            "sector": "Agriculture",
            "character_score": 75,
            "capacity_score": 65,
            "capital_score": 60,
            "collateral_score": 70,
            "conditions_score": 68,
            "dscr": 1.45,
            "icr": 2.8,
            "de_ratio": 2.8,
            "tnw_cr": 45.0,
            "ltv_pct": 68.0,
            "revenue": 120.0,
            "revenue_cagr": 8.0,
            "ebitda_margin_pct": 11.0,
            "esg_score": 65,
            "sector_score": 60,
            "aml_critical_count": 0,
            "forensic_critical_count": 0,
            "hallucination_count": 0,
            "phoenix_companies": [],
            "aml_mandatory_review": False,
            "primary_insight_adjustment": 0.0,
            "has_audit_qualification": False,
            "benfords_result": {"result": "NORMAL", "deviation": 0.03},
        }
    }
}

def get_demo_scenarios():
    """Return list of available scenarios."""
    return [
        {
            "id": v["id"],
            "key": k,
            "name": v["name"],
            "description": v["description"],
            "color": v["color"]
        } for k, v in DEMO_SCENARIOS.items()
    ]

def create_demo_state(scenario_key: str) -> dict:
    """Create a complete pipeline state for a given scenario key ('A', 'B', or 'C')."""
    if scenario_key not in DEMO_SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario_key}")
    
    scenario = DEMO_SCENARIOS[scenario_key]
    analysis_id = f"demo-{scenario['id']}-{uuid.uuid4().hex[:8]}"
    
    # Base state structure
    state = {
        "messages": [],
        "analysis_id": analysis_id,
        "session_id": analysis_id,
        "company_name": scenario["state_override"]["company_name"],
        "documents": [],
        "error_detail": None,
    }
    
    # Inject overrides
    state.update(scenario["state_override"])
    
    return state
