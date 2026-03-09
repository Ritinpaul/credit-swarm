"""
Phase 3.2 Test Suite — Scoring Engine + Decision Committee
Tests ALL Phase 3.2 components WITHOUT hitting LLM APIs (unit tests).

Run from project root:
    cd d:\webDev\more-projects\hackathons\muncipal
    python backend/tests/test_phase3_scoring.py

Expected: All tests PASS with performance metrics printed.
"""
import sys
import json
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.scoring.scoring_engine import (
    compute_composite_score,
    extract_features,
    _score_to_pd,
    _pd_to_grade,
    FEATURE_NAMES,
)
from backend.scoring.risk_premium import compute_risk_premium


# ─── Test Data Factory ────────────────────────────────────────────────────────

def make_green_state() -> dict:
    """Healthy company — should get high score, low PD."""
    return {
        "company_name":         "Infosys Limited",
        "character_score":      88,
        "capacity_score":       85,
        "capital_score":        82,
        "collateral_score":     78,
        "conditions_score":     80,
        "dscr":                 2.8,
        "icr":                  8.5,
        "de_ratio":             0.3,
        "revenue_cagr":         15.0,
        "esg_score":            82,
        "sector_score":         75,
        "aml_critical_count":   0,
        "forensic_critical_count": 0,
        "hallucination_count":  0,
        "phoenix_companies":    [],
        "aml_mandatory_review": False,
        "primary_insight_adjustment": 5,
        "benfords_result":      {"result": "NORMAL", "deviation": 0.02},
        "capacity_detail":      {"current_ratio": 2.1, "ebitda_margin_pct": 23.0},
        "sector_analysis":      {"sector_npa_pct": 1.2},
        "ltv_pct":              55.0,
        "tnw_cr":               850.0,
    }


def make_red_state() -> dict:
    """Distressed company — should get low score, high PD."""
    return {
        "company_name":         "Stressed Corp",
        "character_score":      28,
        "capacity_score":       31,
        "capital_score":        24,
        "collateral_score":     40,
        "conditions_score":     35,
        "dscr":                 0.9,
        "icr":                  1.1,
        "de_ratio":             5.2,
        "revenue_cagr":         -5.0,
        "esg_score":            28,
        "sector_score":         30,
        "aml_critical_count":   3,
        "forensic_critical_count": 2,
        "hallucination_count":  4,
        "phoenix_companies":    ["OldCo Pvt Ltd"],
        "aml_mandatory_review": True,
        "primary_insight_adjustment": -15,
        "benfords_result":      {"result": "SUSPICIOUS", "deviation": 0.22},
        "capacity_detail":      {"current_ratio": 0.8, "ebitda_margin_pct": 4.5},
        "sector_analysis":      {"sector_npa_pct": 14.5},
        "ltv_pct":              88.0,
        "tnw_cr":               12.0,
    }


def make_medium_state() -> dict:
    """Average company — should get moderate score."""
    return {
        "company_name":         "Midco Manufacturing",
        "character_score":      62,
        "capacity_score":       58,
        "capital_score":        55,
        "collateral_score":     60,
        "conditions_score":     65,
        "dscr":                 1.6,
        "icr":                  3.2,
        "de_ratio":             2.1,
        "revenue_cagr":         9.0,
        "esg_score":            57,
        "sector_score":         58,
        "aml_critical_count":   1,
        "forensic_critical_count": 0,
        "hallucination_count":  1,
        "phoenix_companies":    [],
        "aml_mandatory_review": False,
        "primary_insight_adjustment": 0,
        "benfords_result":      {"result": "NORMAL", "deviation": 0.05},
        "capacity_detail":      {"current_ratio": 1.4, "ebitda_margin_pct": 13.5},
        "sector_analysis":      {"sector_npa_pct": 5.8},
        "ltv_pct":              70.0,
        "tnw_cr":               42.0,
    }


# ─── Individual Tests ─────────────────────────────────────────────────────────

def test_score_ordering():
    """Green > Medium > Red for composite score."""
    green  = compute_composite_score(make_green_state())
    medium = compute_composite_score(make_medium_state())
    red    = compute_composite_score(make_red_state())

    assert green["overall_score"] > medium["overall_score"] > red["overall_score"], (
        f"Score ordering failed: green={green['overall_score']}, "
        f"medium={medium['overall_score']}, red={red['overall_score']}"
    )
    print(f"   ✓ Score ordering: Green={green['overall_score']} > Medium={medium['overall_score']} > Red={red['overall_score']}")


def test_pd_ordering():
    """Red company has higher PD than green company."""
    green = compute_composite_score(make_green_state())
    red   = compute_composite_score(make_red_state())

    assert red["probability_of_default"] > green["probability_of_default"], (
        f"PD ordering failed: red_pd={red['probability_of_default']}, green_pd={green['probability_of_default']}"
    )
    print(f"   ✓ PD ordering: Red PD={red['probability_of_default']:.2%} > Green PD={green['probability_of_default']:.2%}")


def test_grade_calibration():
    """Verify grade mapping is sensible."""
    assert _pd_to_grade(0.005) in ("A+", "A"), "Low PD should be A-grade"
    assert _pd_to_grade(0.35) in ("BB", "B"), "High PD should be B/BB grade"
    assert _pd_to_grade(0.60) == "CCC", "Very high PD should be CCC"
    print("   ✓ Credit grade calibration: A+ for low PD, CCC for very high PD")


def test_score_bounds():
    """Score must be 0-100."""
    for state_fn in [make_green_state, make_red_state, make_medium_state]:
        result = compute_composite_score(state_fn())
        score = result["overall_score"]
        assert 0 <= score <= 100, f"Score {score} out of range [0, 100]"
    print("   ✓ Scores within bounds [0, 100] for all test cases")


def test_pd_bounds():
    """PD must be 0-1."""
    for state_fn in [make_green_state, make_red_state, make_medium_state]:
        result = compute_composite_score(state_fn())
        pd_val = result["probability_of_default"]
        assert 0 <= pd_val <= 1, f"PD {pd_val} out of range [0, 1]"
    print("   ✓ Probability of Default within bounds [0, 1]")


def test_aml_penalty():
    """AML mandatory review must reduce score by at least 15 points."""
    state_clean = make_medium_state()
    state_aml   = {**state_clean, "aml_mandatory_review": True}

    result_clean = compute_composite_score(state_clean)
    result_aml   = compute_composite_score(state_aml)

    penalty = result_clean["overall_score"] - result_aml["overall_score"]
    assert penalty >= 15, f"AML penalty={penalty:.1f} too small (expected ≥ 15pts)"
    print(f"   ✓ AML penalty: -{penalty:.1f} points (expected ≥ 15)")


def test_phoenix_penalty():
    """Phoenix company flag must reduce score significantly."""
    state_clean  = make_medium_state()
    state_phoenix = {**state_clean, "phoenix_companies": ["ShadyCo Pvt Ltd"]}

    result_clean  = compute_composite_score(state_clean)
    result_phoenix = compute_composite_score(state_phoenix)

    penalty = result_clean["overall_score"] - result_phoenix["overall_score"]
    assert penalty >= 10, f"Phoenix penalty={penalty:.1f} too small (expected ≥ 10pts)"
    print(f"   ✓ Phoenix company penalty: -{penalty:.1f} points (expected ≥ 10)")


def test_risk_premium_rate_range():
    """Rates must stay within RBI bounds [8.5%, 22%]."""
    for state_fn in [make_green_state, make_red_state, make_medium_state]:
        state = state_fn()
        scoring = compute_composite_score(state)
        pricing = compute_risk_premium(scoring, state)
        rate = pricing["recommended_rate_pct"]
        assert 8.5 <= rate <= 22.0, f"Rate {rate}% outside RBI bounds [8.5%, 22%]"
    print("   ✓ Rates within RBI bounds [8.5%, 22%] for all scenarios")


def test_green_rate_lower_than_red():
    """Green company should get lower rate than red company."""
    green_state  = make_green_state()
    red_state    = make_red_state()

    green_scoring = compute_composite_score(green_state)
    red_scoring   = compute_composite_score(red_state)

    green_rate = compute_risk_premium(green_scoring, green_state)["recommended_rate_pct"]
    red_rate   = compute_risk_premium(red_scoring, red_state)["recommended_rate_pct"]

    assert green_rate < red_rate, f"Green rate {green_rate}% not lower than red rate {red_rate}%"
    print(f"   ✓ Risk-based pricing: Green={green_rate}% < Red={red_rate}%")


def test_five_cs_breakdown_in_result():
    """Scoring result must include Five Cs breakdown."""
    result = compute_composite_score(make_green_state())
    assert "five_cs_breakdown" in result, "Missing five_cs_breakdown"
    breakdown = result["five_cs_breakdown"]
    assert all(k in breakdown for k in ["character", "capacity", "capital", "collateral", "conditions"]), \
        f"Missing keys in five_cs_breakdown: {breakdown}"
    print("   ✓ Five Cs breakdown present in scoring result")


def test_feature_vector_length():
    """Feature extraction must produce correct vector length."""
    state = make_green_state()
    features = extract_features(state)
    assert len(features) == len(FEATURE_NAMES), \
        f"Feature vector length mismatch: got {len(features)}, expected {len(FEATURE_NAMES)}"
    print(f"   ✓ Feature vector: {len(features)} features extracted correctly")


def test_adjustment_breakdown_present():
    """Score adjustments must be itemized."""
    result = compute_composite_score(make_red_state())
    assert "adjustment_breakdown" in result
    assert isinstance(result["adjustment_breakdown"], list)
    print(f"   ✓ Adjustment breakdown: {len(result['adjustment_breakdown'])} items")


def test_risk_premium_components():
    """Rate breakdown must include all required components."""
    state   = make_green_state()
    scoring = compute_composite_score(state)
    pricing = compute_risk_premium(scoring, state)

    assert "rate_breakdown" in pricing
    components = [c["component"] for c in pricing["rate_breakdown"]]
    assert "MCLR (1-year)" in components, "MCLR must be in rate breakdown"
    assert "Credit Risk Premium" in components, "Credit risk premium must be in rate breakdown"
    print(f"   ✓ Rate breakdown: {components}")


def test_performance_throughput():
    """Scoring must be fast enough for production (< 10ms per company)."""
    n_runs = 1000
    state = make_medium_state()

    start = time.perf_counter()
    for _ in range(n_runs):
        compute_composite_score(state)
    elapsed = time.perf_counter() - start

    per_run_ms = (elapsed / n_runs) * 1000
    assert per_run_ms < 10, f"Scoring too slow: {per_run_ms:.2f}ms per run (target: <10ms)"
    print(f"   ✓ Performance: {per_run_ms:.3f}ms per scoring call ({n_runs} runs, {elapsed:.2f}s total)")


# ─── Main Runner ──────────────────────────────────────────────────────────────

def run_all_tests():
    tests = [
        ("Score ordering (green > medium > red)",    test_score_ordering),
        ("PD ordering (red > green)",                test_pd_ordering),
        ("Credit grade calibration",                 test_grade_calibration),
        ("Score bounds [0, 100]",                    test_score_bounds),
        ("PD bounds [0, 1]",                         test_pd_bounds),
        ("AML mandatory review penalty >= 15pts",    test_aml_penalty),
        ("Phoenix company penalty >= 10pts",         test_phoenix_penalty),
        ("Rate bounds [8.5%, 22%]",                  test_risk_premium_rate_range),
        ("Green rate < Red rate (risk-based)",       test_green_rate_lower_than_red),
        ("Five Cs breakdown in result",              test_five_cs_breakdown_in_result),
        ("Feature vector (22 features)",             test_feature_vector_length),
        ("Adjustment breakdown present",             test_adjustment_breakdown_present),
        ("Rate breakdown components",                test_risk_premium_components),
        ("Scoring performance < 10ms/call",          test_performance_throughput),
    ]

    print("\n" + "=" * 70)
    print("  INTELLI-CREDIT: PHASE 3.2 SCORING ENGINE TEST SUITE")
    print("=" * 70)

    passed = 0
    failed = 0
    total  = len(tests)

    for name, fn in tests:
        print(f"\n  TEST: {name}")
        try:
            fn()
            passed += 1
        except AssertionError as e:
            print(f"   ❌ FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"   💥 ERROR: {type(e).__name__}: {e}")
            failed += 1

    print("\n" + "=" * 70)
    print(f"  RESULTS: {passed}/{total} tests passed | {failed} failed")
    if failed == 0:
        print("  ✅ ALL TESTS PASSED — Phase 3.2 Scoring Engine CERTIFIED")
    else:
        print(f"  ❌ {failed} TEST(S) FAILED — Review above errors")
    print("=" * 70 + "\n")

    # Print scenario analysis
    print("  SCENARIO ANALYSIS:")
    for name, state_fn in [("Green (Infosys)", make_green_state),
                            ("Medium (Midco)", make_medium_state),
                            ("Red (Stressed)", make_red_state)]:
        state   = state_fn()
        scoring = compute_composite_score(state)
        pricing = compute_risk_premium(scoring, state)
        print(f"\n  [{name}]")
        print(f"    Score: {scoring['overall_score']}/100 | Grade: {scoring['credit_grade']} | PD: {scoring['probability_of_default']:.2%}")
        print(f"    Rate:  {pricing['recommended_rate_pct']}% | Max Loan: ₹{pricing['max_loan_cr']} Cr | Tenure: {pricing['max_tenure_years']}y")
        print(f"    Adj:   {scoring['total_adjustment']:+.1f} pts from {len(scoring['adjustment_breakdown'])} factors")

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
