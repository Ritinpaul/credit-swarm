"""
Risk Premium Calculator
Computes the loan interest rate based on:
1. Benchmark rate (RBI repo rate + bank spread)
2. Credit risk premium (function of PD and LGD)
3. Liquidity premium (loan tenure)
4. ESG premium/discount
5. Sector stress premium

Final rate = MCLR + Credit Premium + Sector Premium - ESG Discount
"""
from typing import Dict, Any
from loguru import logger


# RBI rates as of March 2026
RBI_REPO_RATE   = 6.25   # %
MCLR_1Y         = 8.70   # Typical 1-year MCLR for Indian banks
BASE_SPREAD     = 1.50   # Bank operating/profit spread above MCLR


def compute_risk_premium(scoring_result: Dict, state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Dynamic interest rate pricing based on borrower-specific risk.
    
    Formula (per RBI risk-based pricing guidelines):
    Rate = MCLR + Credit Risk Premium + Sector Premium - ESG Discount + Tenor Premium
    
    Credit Risk Premium is derived from PD using:
    PD < 0.02  → +0.5%  (minimal risk)
    PD 0.02-0.07 → +1-2% (moderate)
    PD 0.07-0.18 → +2-4% (elevated)
    PD > 0.18  → +4-7%  (high risk, borderline)
    """
    pd          = scoring_result.get("probability_of_default", 0.15)
    grade       = scoring_result.get("credit_grade", "BBB")
    overall     = scoring_result.get("overall_score", 50)
    esg_score   = state.get("esg_score", 60)
    sector_data = state.get("sector_analysis", {})
    sector_npa  = sector_data.get("sector_npa_pct", 5.0)
    aml_flag    = state.get("aml_mandatory_review", False)
    ltv         = state.get("ltv_pct", 70)

    breakdown = []

    # 1. MCLR base
    rate = MCLR_1Y
    breakdown.append({"component": "MCLR (1-year)", "rate": MCLR_1Y, "rationale": "RBI-published benchmark"})

    # 2. Credit risk premium (PD-linked)
    credit_premium = _pd_to_premium(pd)
    rate += credit_premium
    breakdown.append({"component": "Credit Risk Premium", "rate": credit_premium, "rationale": f"PD = {pd:.2%} → {grade}"})

    # 3. Sector stress premium
    if sector_npa > 10:
        sector_premium = 1.5
    elif sector_npa > 7:
        sector_premium = 0.75
    elif sector_npa > 4:
        sector_premium = 0.25
    else:
        sector_premium = 0.0
    if sector_premium:
        rate += sector_premium
        breakdown.append({"component": "Sector Stress Premium", "rate": sector_premium, "rationale": f"Sector NPA: {sector_npa}%"})

    # 4. ESG discount/premium
    if esg_score >= 75:
        esg_adj = -0.25
        esg_note = "Green borrower discount"
    elif esg_score < 40:
        esg_adj = +0.50
        esg_note = "High ESG risk premium"
    else:
        esg_adj = 0.0
        esg_note = "Neutral ESG"
    if esg_adj:
        rate += esg_adj
        breakdown.append({"component": "ESG Adjustment", "rate": esg_adj, "rationale": f"ESG score: {esg_score}/100 – {esg_note}"})

    # 5. AML flag surcharge
    if aml_flag:
        rate += 1.0
        breakdown.append({"component": "AML Enhanced Due Diligence Surcharge", "rate": 1.0, "rationale": "CRITICAL AML signal detected"})

    # 6. LTV-linked collateral quality adjustment
    if ltv > 80:
        rate += 0.5
        breakdown.append({"component": "High LTV Premium", "rate": 0.5, "rationale": f"LTV {ltv}% > 80% threshold"})

    rate = round(min(22.0, max(8.5, rate)), 2)

    # Recommend loan tenure
    if pd < 0.04:
        max_tenure_years = 7
    elif pd < 0.12:
        max_tenure_years = 5
    else:
        max_tenure_years = 3

    # Recommend loan quantum
    tnw = state.get("tnw_cr", 0) or 0
    max_loan_multiple = 4.0 if grade.startswith("A") else 3.0 if grade.startswith("BBB") else 2.0
    max_loan_cr = round(tnw * max_loan_multiple, 1) if tnw else None

    result = {
        "recommended_rate_pct": rate,
        "rate_breakdown":       breakdown,
        "mclr_base":            MCLR_1Y,
        "rbi_repo_rate":        RBI_REPO_RATE,
        "credit_grade":         grade,
        "probability_of_default": pd,
        "max_tenure_years":     max_tenure_years,
        "max_loan_cr":          max_loan_cr,
        "pricing_rationale": (
            f"Rate of {rate}% computed for {grade}-grade borrower. "
            f"PD = {pd:.2%}, Sector NPA = {sector_npa}%. "
            f"Recommended max loan: ₹{max_loan_cr} Cr at {max_tenure_years}-year max tenure."
        ),
    }

    logger.info(
        f"[RiskPremium] Grade={grade} | PD={pd:.2%} | Rate={rate}% | "
        f"Tenure={max_tenure_years}y | MaxLoan=₹{max_loan_cr}Cr"
    )
    return result


def _pd_to_premium(pd: float) -> float:
    """PD to credit risk premium mapping (Basel II / RBI risk-based pricing)."""
    if pd < 0.01:  return 0.25
    if pd < 0.02:  return 0.50
    if pd < 0.04:  return 1.00
    if pd < 0.07:  return 1.75
    if pd < 0.12:  return 2.50
    if pd < 0.18:  return 3.50
    if pd < 0.25:  return 5.00
    return 6.50
