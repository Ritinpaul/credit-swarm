"""
Phase 5.2: Monte Carlo Stress Testing
Simulates 1,000 cash flow scenarios by randomly perturbing key financial ratios
(DSCR, Revenue CAGR, D/E, LTV) according to historically observed SME volatilities.
"""
import numpy as np
from typing import Dict, Any, List
from loguru import logger
from backend.scoring.scoring_engine import compute_composite_score, _pd_to_grade

# Indian SME historical volatilities (standard deviation as a % of the base value)
VOLATILITY = {
    "dscr": 0.25,          # DSCR can swing 25% due to working capital cycles
    "revenue_cagr": 0.40,  # Revenue growth is highly volatile (40%)
    "de_ratio": 0.15,      # Leverage is relatively stable short-term
    "ltv_pct": 0.10,       # Asset values are stable
}

def run_monte_carlo(base_state: Dict[str, Any], n_simulations: int = 1000) -> Dict[str, Any]:
    """
    Run N simulations perturbing core financials, re-calculating the composite score each time.
    Returns the distribution of PD, Scores, and worst-case scenarios.
    """
    logger.info(f"[StressTest] Running {n_simulations} Monte Carlo simulations...")

    base_dscr = base_state.get("dscr") or 1.2
    base_rev  = base_state.get("revenue_cagr") or 8.0
    base_de   = base_state.get("de_ratio") or 2.5
    base_ltv  = base_state.get("ltv_pct") or 70.0

    # Ensure base parameters have fallback defaults internally if they were zero/missing, 
    # to avoid zero-multiplication issues.
    base_dscr = max(0.1, base_dscr)
    base_rev  = base_rev if base_rev != 0 else 5.0
    base_de   = max(0.1, base_de)
    base_ltv  = max(10.0, base_ltv)

    # Generate normal distributions for each variable
    np.random.seed(42) # For reproducibility in demos/tests
    dscr_samples = np.random.normal(loc=base_dscr, scale=base_dscr * VOLATILITY["dscr"], size=n_simulations)
    rev_samples  = np.random.normal(loc=base_rev,  scale=abs(base_rev) * VOLATILITY["revenue_cagr"], size=n_simulations)
    de_samples   = np.random.normal(loc=base_de,   scale=base_de * VOLATILITY["de_ratio"], size=n_simulations)
    ltv_samples  = np.random.normal(loc=base_ltv,  scale=base_ltv * VOLATILITY["ltv_pct"], size=n_simulations)

    # Note: LTV shouldn't go above 100 or below 0 typically, DE shouldn't go below 0
    dscr_samples = np.clip(dscr_samples, 0.1, 10.0)
    de_samples   = np.clip(de_samples, 0.0, 100.0)
    ltv_samples  = np.clip(ltv_samples, 0.0, 200.0)

    results_pd = []
    results_score = []
    downgrade_count = 0
    
    # We need the base grade to calculate downgrades
    base_result = compute_composite_score(base_state)
    base_pd = base_result["probability_of_default"]
    base_score = base_result["overall_score"]
    base_grade = base_result["credit_grade"]

    for i in range(n_simulations):
        # Create a shallow copy of the state and inject the sampled values
        sim_state = dict(base_state)
        sim_state["dscr"] = float(dscr_samples[i])
        sim_state["revenue_cagr"] = float(rev_samples[i])
        sim_state["de_ratio"] = float(de_samples[i])
        sim_state["ltv_pct"] = float(ltv_samples[i])
        
        # Calculate new score
        sim_res = compute_composite_score(sim_state)
        
        
        # We need to map the changes in DSCR, Rev, DE, LTV into the capacity mapping conceptually,
        # but since compute_composite_score uses the base features `capacity_score` directly 
        # (which is static unless we dynamically recalculate it), we need a dynamic heuristic 
        # penalty applied during the stress test loop to truly move the needle.
        
        # Heuristic dynamic adjustment:
        dscr_drop = base_dscr - dscr_samples[i]
        rev_drop = base_rev - rev_samples[i]
        
        penalty_score = sim_res["overall_score"]
        
        # -1 score for every 0.1 drop in DSCR below base
        if dscr_drop > 0:
            penalty_score -= (dscr_drop / 0.1) * 1.5
            
        # -1 score for every 5% drop in Rev below base
        if rev_drop > 0:
            penalty_score -= (rev_drop / 5.0) * 1.0
            
        penalty_score = max(0.0, min(100.0, penalty_score))
        
        # Re-calc PD from adjusted score (using the logic in _score_to_pd conceptually)
        import math
        k = 0.10
        midpoint = 50
        raw = 1 / (1 + math.exp(k * (penalty_score - midpoint)))
        sim_pd = round(min(0.99, max(0.01, raw * 0.8 + 0.02)), 4)
        
        results_pd.append(sim_pd)
        results_score.append(penalty_score)
        
        # Track downgrades
        if sim_pd > base_pd * 1.5:  # Arbitrary threshold: if PD increases by 50%, call it a functional downgrade
            downgrade_count += 1

    # Calculate percentiles
    p5_pd = np.percentile(results_pd, 5)
    p50_pd = np.percentile(results_pd, 50)
    p95_pd = np.percentile(results_pd, 95)
    
    p5_score = np.percentile(results_score, 5)
    p50_score = np.percentile(results_score, 50)
    p95_score = np.percentile(results_score, 95)
    
    worst_case_pd = max(results_pd)
    worst_case_grade = _pd_to_grade(worst_case_pd)
    
    prob_downgrade = (downgrade_count / n_simulations) * 100.0
    
    logger.info(f"[StressTest] Base PD={base_pd:.2%} | P95 PD={p95_pd:.2%} | Downgrade Prob={prob_downgrade:.1f}%")

    return {
        "n_simulations": n_simulations,
        "base_pd": round(base_pd, 4),
        "base_score": round(base_score, 1),
        "base_grade": base_grade,
        "p5_pd": round(float(p5_pd), 4),
        "p50_pd": round(float(p50_pd), 4),
        "p95_pd": round(float(p95_pd), 4),
        "p5_score": round(float(p5_score), 1),
        "p50_score": round(float(p50_score), 1),
        "p95_score": round(float(p95_score), 1),
        "worst_case_pd": round(worst_case_pd, 4),
        "worst_case_grade": worst_case_grade,
        "prob_downgrade_pct": round(prob_downgrade, 1),
    }
