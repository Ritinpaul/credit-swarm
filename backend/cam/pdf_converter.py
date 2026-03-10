"""
CAM PDF Generator - Professional Credit Appraisal Memorandum in PDF format.

Uses fpdf2 (pure-Python) to produce a clean PDF from pipeline state.
No system dependencies required (unlike ReportLab/wkhtmltopdf).

NOTE: Helvetica (core PDF font) only supports Latin-1.  All text is run
through _sanitize() before writing to replace/strip non-Latin-1 chars.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from fpdf import FPDF
from loguru import logger

# ── Unicode → Latin-1 replacements ───────────────────────────────────────────
# fpdf2 Helvetica (core font) only supports ISO 8859-1.
_UNICODE_MAP = str.maketrans({
    "\u2014": "--",    # em dash  —
    "\u2013": "-",     # en dash  –
    "\u2012": "-",     # figure dash
    "\u2010": "-",     # hyphen
    "\u2018": "'",     # left single quote
    "\u2019": "'",     # right single quote
    "\u201c": '"',     # left double quote
    "\u201d": '"',     # right double quote
    "\u2026": "...",   # ellipsis
    "\u20b9": "Rs",    # Indian Rupee sign ₹
    "\u00d7": "x",     # multiplication sign ×
    "\u2265": ">=",    # ≥
    "\u2264": "<=",    # ≤
    "\u2260": "!=",    # ≠
    "\u00b0": " deg",  # degree sign °
    "\u00b1": "+/-",   # plus-minus ±
    "\u2122": "(TM)",  # trademark
    "\u00ae": "(R)",   # registered
    "\u00a9": "(c)",   # copyright
    # Status emoji
    "\u2705": "[OK]",       # ✅
    "\u274c": "[FAIL]",     # ❌
    "\u26a0": "[WARN]",     # ⚠
    "\ufe0f": "",           # VS-16 variation selector
    "\u2757": "!",          # ❗
    "\u2139": "(i)",        # ℹ
    "\U0001f534": "[RED]",  # 🔴
    "\U0001f7e1": "[AMB]",  # 🟡
    "\U0001f7e2": "[GRN]",  # 🟢
    "\U0001f53c": "[UP]",   # 🔼
    "\U0001f53d": "[DN]",   # 🔽
})


def _sanitize(text: str) -> str:
    """Replace/strip characters not supported by Helvetica (Latin-1)."""
    if not isinstance(text, str):
        text = str(text)
    text = text.translate(_UNICODE_MAP)
    # Drop any remaining non-Latin-1 chars
    return text.encode("latin-1", errors="ignore").decode("latin-1")



class CAMPDF(FPDF):
    """Custom FPDF subclass with CAM header/footer and helpers."""

    _company: str = ""
    _analysis_id: str = ""

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 58, 95)
        self.cell(0, 8, "INTELLI-CREDIT  |  Credit Appraisal Memorandum", align="L")
        self.cell(0, 8, _sanitize(self._company), align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(30, 58, 95)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(150, 150, 150)
        self.cell(
            0, 10,
            _sanitize(f"Page {self.page_no()}/{{nb}}  |  Generated {datetime.utcnow().strftime('%d %b %Y %H:%M UTC')}  |  Analysis: {self._analysis_id}"),
            align="C",
        )

    def section_title(self, title: str):
        """Add a bold section heading."""
        self.ln(4)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(30, 58, 95)
        self.cell(0, 8, _sanitize(title), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)

    def key_value_table(self, rows: list[tuple[str, str]]):
        """Add a two-column key-value table."""
        self.set_font("Helvetica", "", 10)
        col_w = [55, 125]
        for key, value in rows:
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(50, 50, 50)
            self.cell(col_w[0], 7, _sanitize(key), border=1)
            self.set_font("Helvetica", "", 10)
            self.set_text_color(30, 30, 30)
            self.cell(col_w[1], 7, _sanitize(str(value)), border=1, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def data_table(self, headers: list[str], rows: list[list[str]], col_widths: list[int] | None = None):
        """Add a multi-column data table with header shading."""
        n = len(headers)
        widths = col_widths or [int(180 / n)] * n

        # Header
        self.set_fill_color(30, 58, 95)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 9)
        for i, h in enumerate(headers):
            self.cell(widths[i], 7, _sanitize(h), border=1, fill=True)
        self.ln()

        # Data
        self.set_text_color(30, 30, 30)
        self.set_font("Helvetica", "", 9)
        for row in rows:
            for i, val in enumerate(row):
                self.cell(widths[i], 7, _sanitize(str(val)), border=1)
            self.ln()
        self.ln(3)

    def bullet_list(self, items: list[str]):
        """Add a bulleted list."""
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        for item in items:
            self.cell(5, 6, "")
            self.cell(0, 6, _sanitize(f"*  {item}"), new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def body_text(self, text: str):
        """Add a paragraph of body text."""
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 6, _sanitize(text))
        self.ln(2)


def _score_label(score) -> str:
    if not isinstance(score, (int, float)):
        return "N/A"
    if score >= 80: return "Excellent"
    if score >= 70: return "Good"
    if score >= 60: return "Satisfactory"
    if score >= 50: return "Below Average"
    return "Poor"


def _verdict_label(verdict: str) -> str:
    return {
        "APPROVE": "APPROVED",
        "CONDITIONAL_APPROVE": "CONDITIONALLY APPROVED",
        "REJECT": "REJECTED",
        "ESCALATE_SENIOR": "ESCALATED TO SENIOR MANAGEMENT",
    }.get(verdict, verdict)


# ─── Main Generator ──────────────────────────────────────────────────────────

def generate_cam_pdf(state: Dict[str, Any], output_dir: Path) -> Path:
    """
    Generate a professional Credit Appraisal Memorandum as .pdf.

    Args:
        state: Full CreditState dict from LangGraph orchestrator
        output_dir: Directory to write the output file

    Returns:
        Path to the generated .pdf file
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    analysis_id = state.get("analysis_id", "unknown")
    pdf_path = output_dir / f"{analysis_id}.pdf"

    company = state.get("company_name", "Unknown Company")
    verdict = state.get("verdict", "UNKNOWN")
    score   = state.get("overall_score", "N/A")
    grade   = state.get("credit_grade", "N/A")
    pd_val  = state.get("probability_of_default", 0)
    sector  = state.get("sector", "N/A")

    pdf = CAMPDF()
    pdf._company = company
    pdf._analysis_id = analysis_id
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # ── Title ─────────────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(30, 58, 95)
    pdf.cell(0, 12, "CREDIT APPRAISAL MEMORANDUM", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, _sanitize("Intelli-Credit AI -- Multi-Agent Analysis Report"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    # ── 1. Application Overview ───────────────────────────────────────────────
    pdf.section_title("1. Application Overview")
    pdf.key_value_table([
        ("Company Name", company),
        ("Sector / Industry", sector or "N/A"),
        ("Analysis ID", analysis_id),
        ("Report Date", datetime.utcnow().strftime("%d %B %Y")),
        ("Generated By", "Intelli-Credit 16-Agent AI Pipeline"),
    ])

    # ── 2. Executive Summary ──────────────────────────────────────────────────
    pdf.section_title("2. Executive Summary")
    pd_str = f"{pd_val:.2%}" if isinstance(pd_val, (int, float)) else str(pd_val)
    scoring_method = state.get("scoring_result", {}).get("scoring_method", "composite_rule_based")
    pdf.key_value_table([
        ("Final Verdict", _verdict_label(verdict)),
        ("Credit Score", f"{score}/100"),
        ("Credit Grade", str(grade)),
        ("Probability of Default", pd_str),
        ("Scoring Method", scoring_method),
    ])

    # ── 3. Recommended Terms ──────────────────────────────────────────────────
    pdf.section_title("3. Recommended Terms")
    loan = state.get("recommended_loan_cr", "N/A")
    rate = state.get("recommended_rate_pct", "N/A")
    risk_premium = state.get("risk_premium_result", {})
    tenure = risk_premium.get("max_tenure_years", "N/A")
    pdf.key_value_table([
        ("Loan Amount", f"Rs {loan} Crore" if loan != "N/A" else "N/A"),
        ("Interest Rate", f"{rate}% p.a." if rate != "N/A" else "N/A"),
        ("Maximum Tenure", f"{tenure} years" if tenure != "N/A" else "N/A"),
        ("Pricing Rationale", state.get("pricing_rationale", "See rate breakdown")),
    ])

    # ── 4. Five Cs Assessment ─────────────────────────────────────────────────
    pdf.section_title("4. Five Cs Assessment")
    five_cs = state.get("scoring_result", {}).get("five_cs_breakdown", {})
    cs = [
        ("Character",  five_cs.get("character", state.get("character_score", "N/A"))),
        ("Capacity",   five_cs.get("capacity", state.get("capacity_score", "N/A"))),
        ("Capital",    five_cs.get("capital", state.get("capital_score", "N/A"))),
        ("Collateral", five_cs.get("collateral", state.get("collateral_score", "N/A"))),
        ("Conditions", five_cs.get("conditions", state.get("conditions_score", "N/A"))),
    ]
    pdf.data_table(
        ["Credit Factor", "Score (/100)", "Assessment"],
        [[name, str(val), _score_label(val)] for name, val in cs],
        col_widths=[50, 40, 90],
    )

    # ── 5. Key Financial Ratios ───────────────────────────────────────────────
    pdf.section_title("5. Key Financial Ratios")
    pdf.data_table(
        ["Ratio", "Value", "Benchmark"],
        [
            ["DSCR",              f"{state.get('dscr', 'N/A')}x",    ">= 1.25x"],
            ["ICR",               f"{state.get('icr', 'N/A')}x",     ">= 2.0x"],
            ["D/E Ratio",         f"{state.get('de_ratio', 'N/A')}x", "<= 3.0x"],
            ["Tangible Net Worth", f"Rs {state.get('tnw_cr', 'N/A')} Cr", "Positive & Growing"],
            ["LTV Ratio",         f"{state.get('ltv_pct', 'N/A')}%", "<= 75%"],
            ["Revenue CAGR",      f"{state.get('revenue_cagr', 'N/A')}%", ">= 10%"],
        ],
        col_widths=[50, 50, 80],
    )

    # ── 6. Decision Rationale ─────────────────────────────────────────────────
    pdf.section_title("6. Decision Rationale")
    pdf.body_text(state.get("judge_rationale", "Refer to full decision brief."))

    # ── 7. Adversarial Debate ─────────────────────────────────────────────────
    pdf.section_title("7. Adversarial Debate Summary")
    pdf.data_table(
        ["Side", "Summary"],
        [
            ["Prosecution (Risk Case)", state.get("prosecution_brief", "N/A")],
            ["Defense (Approval Case)", state.get("defense_brief", "N/A")],
        ],
        col_widths=[55, 125],
    )

    # ── 8. Mandatory Conditions ───────────────────────────────────────────────
    conditions = state.get("mandatory_conditions", [])
    if conditions:
        pdf.section_title("8. Mandatory Conditions")
        pdf.bullet_list([str(c) for c in conditions])

    # ── 9. Financial Covenants ────────────────────────────────────────────────
    covenants = state.get("loan_covenants", [])
    if covenants:
        pdf.section_title("9. Financial Covenants")
        pdf.bullet_list([str(c) for c in covenants])

    # ── 10. Red Flags ─────────────────────────────────────────────────────────
    red_flags = state.get("red_flags", [])
    if red_flags:
        pdf.section_title("10. Red Flags & Alerts")
        items = []
        for flag in red_flags:
            if isinstance(flag, dict):
                items.append(flag.get("finding", flag.get("title", str(flag))))
            else:
                items.append(str(flag))
        pdf.bullet_list(items)

    # ── 11. Constitutional Bias Audit ─────────────────────────────────────────
    pdf.section_title("11. Constitutional Bias Audit")
    bias_ok = not state.get("bias_detected", False)
    status = "PASSED — No discriminatory bias detected" if bias_ok else "ISSUES FOUND — Review required"
    pdf.body_text(f"Bias Check: {status}")
    bias_report = state.get("bias_report", "")
    if bias_report:
        pdf.body_text(bias_report)

    # ── 12. Stress Test & Scenario Analysis ───────────────────────────────────
    stress_res = state.get("stress_test_result")
    whatif_res = state.get("whatif_results")
    
    if stress_res or whatif_res:
        pdf.section_title("12. Stress Test & Scenario Analysis")
        
        if stress_res:
            from backend.scoring.scoring_engine import _pd_to_grade
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 8, _sanitize("Monte Carlo Simulation (1,000 Cash Flow Scenarios)"), new_x="LMARGIN", new_y="NEXT")
            pdf.data_table(
                ["Scenario", "PD", "Implied Grade"],
                [
                    ["Base Case", f"{stress_res['base_pd']:.2%}", stress_res['base_grade']],
                    ["P50 (Median)", f"{stress_res['p50_pd']:.2%}", _pd_to_grade(stress_res['p50_pd'])],
                    ["P95 (Severe Stress)", f"{stress_res['p95_pd']:.2%}", _pd_to_grade(stress_res['p95_pd'])],
                    ["Worst Case Observed", f"{stress_res['worst_case_pd']:.2%}", stress_res['worst_case_grade']],
                ],
                col_widths=[80, 50, 50]
            )
            pdf.body_text(f"Probability of Downgrade under Stress: {stress_res['prob_downgrade_pct']}%")
            
        if whatif_res:
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 8, _sanitize("Deterministic What-If Shocks"), new_x="LMARGIN", new_y="NEXT")
            
            rows = []
            for w in whatif_res:
                rows.append([
                    w["name"][:20],
                    str(w["score_delta"]),
                    f"{w['new_pd']:.2%}",
                    w["new_grade"],
                    w["recommended_action"][:20]
                ])
            
            pdf.data_table(
                ["Scenario", "Score Δ", "New PD", "Grade", "Action"],
                rows,
                col_widths=[60, 25, 35, 20, 40]
            )

    # ── Disclaimer ────────────────────────────────────────────────────────────
    pdf.ln(8)
    pdf.set_font("Helvetica", "I", 7)
    pdf.set_text_color(150, 150, 150)
    pdf.multi_cell(
        0, 5,
        _sanitize(
            "This report was generated by the Intelli-Credit AI Multi-Agent System. "
            "It is advisory in nature and should be reviewed by authorized credit officers "
            "before any lending decision is made."
        ),
        align="C",
    )

    # ── Save ──────────────────────────────────────────────────────────────────
    pdf.output(str(pdf_path))
    logger.success(f"[CAM Generator] PDF saved: {pdf_path}")
    return pdf_path
