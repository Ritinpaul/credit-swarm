"""
Phase 5.2: What-If Scenario Engine
Applies deterministic macroeconomic and firm-specific shocks to observe the precise delta 
in Credit Score, Probability of Default (PD), and Credit Grade.
"""
from typing import Dict, Any, List
from loguru import logger
from backend.scoring.scoring_engine import compute_composite_score

PREDEFINED_SCENARIOS = [
    {
        "id": "severe_revenue_drop",
        "name": "Severe Revenue Drop (-30%)",
        "description": "Tests resilience against a sudden 30% contraction in top-line revenue.",
        "overrides": {"revenue_cagr": -30.0, "capacity_score_delta": -15}
    },
    {
        "id": "interest_rate_hike",
        "name": "Rate Hike Stress (+200 bps)",
        "description": "Tests DSCR survival if interest rates jump by 2%, squeezing liquidity.",
        "overrides": {"dscr_delta": -0.3, "conditions_score_delta": -10}
    },
    {
        "id": "collateral_haircut",
        "name": "Collateral Haircut (LTV +20%)",
        "description": "Asset valuations crash, driving LTV up by 20 percentage points.",
        "overrides": {"ltv_pct_delta": 20.0, "collateral_score_delta": -12}
    },
    {
        "id": "promoter_stake_dilution",
        "name": "Promoter Stake Dilution",
        "description": "Character and Capial score drops due to perceived lower skin-in-the-game.",
        "overrides": {"character_score_delta": -10, "capital_score_delta": -10}
    }
]

def run_whatif(base_state: Dict[str, Any], overrides: Dict[str, float] = None) -> Dict[str, Any]:
    """
    Run a single what-if scenario.
    `overrides` can contain explicit replacements (e.g. "revenue_cagr": 5)
    or deltas (e.g. "capacity_score_delta": -10).
    """
    sim_state = dict(base_state)
    
    # Base baseline
    base_res = compute_composite_score(base_state)
    
    overrides = overrides or {}
    
    # Apply overrides and deltas
    for k, v in overrides.items():
        if k.endswith("_delta"):
            base_key = k.replace("_delta", "")
            # Apply delta if base_key exists, otherwise assume base was 50 (for scores) or 1.0 (for ratios)
            fallback = 50.0 if "score" in base_key else 1.0
            current_val = sim_state.get(base_key)
            if current_val is None:
                current_val = fallback
            sim_state[base_key] = max(0, current_val + v)  # Don't go below 0
        else:
            # Direct override
            sim_state[k] = v
            
    # Re-score
    sim_res = compute_composite_score(sim_state)
    
    return {
        "score": sim_res["overall_score"],
        "pd": sim_res["probability_of_default"],
        "grade": sim_res["credit_grade"],
        "score_delta": round(sim_res["overall_score"] - base_res["overall_score"], 1),
        "pd_delta": round(sim_res["probability_of_default"] - base_res["probability_of_default"], 4)
    }

def run_all_whatif_scenarios(base_state: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Run all predefined scenarios and return the comparison list."""
    results = []
    
    for scenario in PREDEFINED_SCENARIOS:
        logger.info(f"[WhatIf] Running scenario: {scenario['name']}")
        res = run_whatif(base_state, scenario["overrides"])
        
        # Decide an action based on grade impact
        action = "MONITOR"
        if res["grade"] in ["B", "CCC"]:
            action = "LTV/COVENANT TRIGGER REQUIRED"
        elif res["score_delta"] <= -10:
            action = "REVIEW PRICING"
            
        results.append({
            "id": scenario["id"],
            "name": scenario["name"],
            "description": scenario["description"],
            "new_score": res["score"],
            "new_grade": res["grade"],
            "new_pd": res["pd"],
            "score_delta": res["score_delta"],
            "pd_delta": res["pd_delta"],
            "recommended_action": action
        })
        
    return results
