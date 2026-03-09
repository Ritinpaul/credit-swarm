"""
Phase 4 Integration Test Suite — CAM Document Generation.
Tests DOCX + PDF generation from pipeline state WITHOUT hitting LLM APIs.

Run from project root:
    cd d:\\webDev\\more-projects\\hackathons\\muncipal
    python -W ignore backend/tests/test_phase4_cam.py
"""
import sys
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.cam.cam_generator import generate_cam_docx
from backend.cam.pdf_converter import generate_cam_pdf
from backend.agents.orchestrator import node_generate_cam, CreditState


# ─── Shared Test State (from Phase 3 fixture) ────────────────────────────────

CAM_STATE = {
    "company_name":         "Testco Industries Pvt Ltd",
    "analysis_id":          "test-cam-001",
    "session_id":           "test-cam-001",
    "sector":               "Manufacturing",
    # Five Cs
    "character_score":      74,
    "capacity_score":       68,
    "capital_score":        62,
    "collateral_score":     70,
    "conditions_score":     72,
    # Financial ratios
    "dscr":                 1.7,
    "icr":                  4.1,
    "de_ratio":             2.1,
    "tnw_cr":               38.5,
    "ltv_pct":              68.0,
    "revenue_cagr":         12.0,
    # Scoring
    "scoring_result": {
        "overall_score":            69.2,
        "probability_of_default":   0.078,
        "credit_grade":             "BBB+",
        "scoring_method":           "composite_rule_based",
        "five_cs_breakdown": {
            "character": 74, "capacity": 68, "capital": 62,
            "collateral": 70, "conditions": 72,
        },
    },
    "risk_premium_result": {
        "recommended_rate_pct":  12.5,
        "max_loan_cr":           75.0,
        "max_tenure_years":      5,
        "pricing_rationale":     "Base MCLR 8.5% + risk premium 4.0%",
        "rate_breakdown":        [{"component": "MCLR", "bps": 850}],
        "credit_grade":          "BBB+",
        "probability_of_default": 0.078,
    },
    "overall_score":            69.2,
    "probability_of_default":   0.078,
    "credit_grade":             "BBB+",
    "recommended_rate_pct":     12.5,
    "recommended_loan_cr":      75.0,
    "pricing_rationale":        "Base MCLR 8.5% + risk premium 4.0%",
    # Decision Committee
    "verdict":                  "CONDITIONAL_APPROVE",
    "judge_rationale":          "Adequate capacity and clean character offset moderate leverage. Approve with conditions.",
    "prosecution_brief":        "D/E ratio of 2.1x is a moderate concern requiring monitoring.",
    "defense_brief":            "Strong DSCR of 1.7x and clean promoter record support conditional approval.",
    "mandatory_conditions":     ["Quarterly MIS reports", "Promoter personal guarantee"],
    "loan_covenants":           ["Maintain D/E < 3.0x", "Min DSCR 1.3x"],
    # Constitutional Audit
    "bias_detected":            False,
    "bias_report":              "Constitutional audit passed — decision is financially justified, no bias detected.",
    # Red flags
    "red_flags":                [{"finding": "AML: Director DIN discrepancy", "severity": "LOW"}],
}


# ─── Test 1: DOCX Generation ─────────────────────────────────────────────────

def test_cam_docx_generation():
    """generate_cam_docx should produce a valid .docx file with expected content."""
    tmp = Path(tempfile.mkdtemp())
    try:
        path = generate_cam_docx(CAM_STATE, tmp)
        assert path.exists(), f"DOCX file not created: {path}"
        assert path.suffix == ".docx"
        assert path.stat().st_size > 1000, f"DOCX too small: {path.stat().st_size} bytes"

        # Verify it's a valid DOCX by opening it
        from docx import Document
        doc = Document(str(path))
        full_text = "\n".join([p.text for p in doc.paragraphs])
        assert "CREDIT APPRAISAL MEMORANDUM" in full_text, "Missing CAM title"
        assert "Testco Industries" in full_text, "Missing company name"
        assert "CONDITIONAL" in full_text.upper(), "Missing verdict"

        print(f"   DOCX: {path.name} | {path.stat().st_size:,} bytes | {len(doc.paragraphs)} paragraphs")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ─── Test 2: PDF Generation ──────────────────────────────────────────────────

def test_cam_pdf_generation():
    """generate_cam_pdf should produce a valid .pdf file."""
    tmp = Path(tempfile.mkdtemp())
    try:
        path = generate_cam_pdf(CAM_STATE, tmp)
        assert path.exists(), f"PDF file not created: {path}"
        assert path.suffix == ".pdf"
        assert path.stat().st_size > 1000, f"PDF too small: {path.stat().st_size} bytes"

        # Check PDF header magic bytes
        with open(path, "rb") as f:
            header = f.read(5)
        assert header == b"%PDF-", f"Not a valid PDF: header={header}"

        print(f"   PDF: {path.name} | {path.stat().st_size:,} bytes")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ─── Test 3: Node Integration ────────────────────────────────────────────────

def test_node_generate_cam():
    """node_generate_cam should return cam_docx_path and cam_pdf_path."""
    import asyncio

    async def _run():
        result = await node_generate_cam(CAM_STATE)
        return result

    result = asyncio.run(_run())
    assert "cam_docx_path" in result, "Missing cam_docx_path"
    assert "cam_pdf_path" in result, "Missing cam_pdf_path"

    if result["cam_docx_path"]:
        assert Path(result["cam_docx_path"]).exists(), f"DOCX not found: {result['cam_docx_path']}"
        print(f"   Node DOCX: {result['cam_docx_path']}")
    if result["cam_pdf_path"]:
        assert Path(result["cam_pdf_path"]).exists(), f"PDF not found: {result['cam_pdf_path']}"
        print(f"   Node PDF: {result['cam_pdf_path']}")


# ─── Test 4: Empty State Handling ─────────────────────────────────────────────

def test_cam_with_minimal_state():
    """CAM generators should handle minimal state without crashing."""
    minimal_state = {
        "company_name": "MinimalCo",
        "analysis_id": "test-minimal-001",
    }
    tmp = Path(tempfile.mkdtemp())
    try:
        docx_path = generate_cam_docx(minimal_state, tmp)
        pdf_path = generate_cam_pdf(minimal_state, tmp)
        assert docx_path.exists(), "DOCX not created for minimal state"
        assert pdf_path.exists(), "PDF not created for minimal state"
        print(f"   Minimal: DOCX={docx_path.stat().st_size:,}B | PDF={pdf_path.stat().st_size:,}B")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ─── Test 5: State with All Verdicts ─────────────────────────────────────────

def test_cam_all_verdicts():
    """CAM should render correctly for all verdict types."""
    for verdict in ["APPROVE", "CONDITIONAL_APPROVE", "REJECT", "ESCALATE_SENIOR"]:
        state = dict(CAM_STATE)
        state["verdict"] = verdict
        state["analysis_id"] = f"test-verdict-{verdict.lower()}"

        tmp = Path(tempfile.mkdtemp())
        try:
            docx_path = generate_cam_docx(state, tmp)
            pdf_path = generate_cam_pdf(state, tmp)
            assert docx_path.exists(), f"DOCX missing for verdict {verdict}"
            assert pdf_path.exists(), f"PDF missing for verdict {verdict}"
            print(f"   {verdict}: DOCX={docx_path.stat().st_size:,}B | PDF={pdf_path.stat().st_size:,}B")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


# ─── Main Runner ──────────────────────────────────────────────────────────────

def run_all_tests():
    tests = [
        ("DOCX generation from full state",     test_cam_docx_generation),
        ("PDF generation from full state",       test_cam_pdf_generation),
        ("node_generate_cam integration",        test_node_generate_cam),
        ("Minimal state handling",               test_cam_with_minimal_state),
        ("All verdict types render correctly",   test_cam_all_verdicts),
    ]

    print("\n" + "=" * 70)
    print("  INTELLI-CREDIT: PHASE 4 CAM GENERATION TEST SUITE")
    print("=" * 70)

    passed = failed = 0
    for name, fn in tests:
        print(f"\n  TEST: {name}")
        try:
            fn()
            passed += 1
        except AssertionError as e:
            print(f"   FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"   ERROR: {type(e).__name__}: {e}")
            failed += 1

    print("\n" + "=" * 70)
    print(f"  RESULTS: {passed}/{len(tests)} passed | {failed} failed")
    if failed == 0:
        print("  ALL TESTS PASSED -- Phase 4 CAM Generation CERTIFIED")
    else:
        print(f"  {failed} TEST(S) FAILED -- Review above errors")
    print("=" * 70 + "\n")

    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
