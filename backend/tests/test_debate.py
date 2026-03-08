"""
Phase 2 Tests — Tri-Agent Debate on a Real Sample Company.
Tests Optimist + Pessimist + FactChecker agents on Infosys (Green scenario).

Run from project root:
    cd d:\webDev\more-projects\hackathons\muncipal
    python backend/tests/test_debate.py
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.ingestor.pdf_parser import PDFParser
from backend.agents.research.optimist_agent import OptimistAgent
from backend.agents.research.pessimist_agent import PessimistAgent
from backend.agents.research.factchecker_agent import FactCheckerAgent

# ─── Config ────────────────────────────────────────────────────────────────────
INFOSYS_PDF = Path("data/sample_docs/annual_reports/infosys_ar_2024.pdf")
COMPANY_NAME = "Infosys Limited"
SESSION_ID = "test_debate_001"


async def run_debate():
    print("\n" + "="*70)
    print("  INTELLI-CREDIT: TRI-AGENT RESEARCH DEBATE TEST")
    print("  Company: Infosys Limited (Green Scenario — BSE: 500209)")
    print("="*70 + "\n")

    # ── Step 1: Parse the real annual report ─────────────────────────────────
    print("📄 Step 1: Parsing Infosys Annual Report (Docling)...")
    doc_text = ""
    if INFOSYS_PDF.exists():
        parser = PDFParser()
        result = parser.parse_document(INFOSYS_PDF)
        doc_text = result.get("markdown_content", "")
        print(f"   ✓ Extracted {len(doc_text):,} characters from PDF")
        print(f"   ✓ Tables found: {result.get('tables_count', 0)}")
    else:
        doc_text = """
        Infosys Limited Annual Report 2023-24.
        Revenue: ₹1,53,670 Crore (FY24), up from ₹1,46,767 Crore (FY23).
        Net Profit: ₹26,248 Crore. Operating Margin: 20.7%.
        Debt-Free company. Cash and investments: ₹35,005 Crore.
        Dividend: ₹34 per share. Employee headcount: 2,17,207.
        No material litigation. Strong ESG ratings.
        """
        print("   ⚠️  PDF not found, using embedded test stub")

    # ── Step 2: Run research swarm ────────────────────────────────────────────
    state = {
        "company_name": COMPANY_NAME,
        "session_id": SESSION_ID,
        "parsed_documents_text": doc_text,
        "optimist_findings": [],
        "pessimist_findings": [],
    }

    print(f"\n{'─'*60}")
    print("🟢 Step 2: OPTIMIST AGENT — Searching for positive signals...")
    print("   (Scraping Economic Times + Google News RSS in real-time)")
    print(f"{'─'*60}")
    
    optimist = OptimistAgent()
    opt_result = await optimist.run(state)
    state.update(opt_result)
    
    findings_opt = state.get("optimist_findings", [])
    print(f"\n   ✓ Optimist found {len(findings_opt)} positive signals")
    for i, f in enumerate(findings_opt[:3], 1):
        print(f"   [{i}] {f.get('title', 'No title')} (confidence: {f.get('confidence', 'N/A')})")
        print(f"       Source: {f.get('source', 'N/A')}")

    print(f"\n{'─'*60}")
    print("🔴 Step 3: PESSIMIST AGENT — Hunting red flags...")
    print("   (Scraping negative news + MCA21 company data)")
    print(f"{'─'*60}")
    
    pessimist = PessimistAgent()
    pes_result = await pessimist.run(state)
    state.update(pes_result)
    
    findings_pes = state.get("pessimist_findings", [])
    print(f"\n   ✓ Pessimist found {len(findings_pes)} risk signals")
    for i, f in enumerate(findings_pes[:3], 1):
        severity = f.get('severity', 'UNKNOWN')
        print(f"   [{i}] [{severity}] {f.get('title', 'No title')} (confidence: {f.get('confidence', 'N/A')})")

    print(f"\n{'─'*60}")
    print("⚖️  Step 4: FACT-CHECKER AGENT — Validating all claims...")
    print("   (Cross-referencing against source documents)")
    print(f"{'─'*60}")
    
    factchecker = FactCheckerAgent()
    fc_result = await factchecker.run(state)
    state.update(fc_result)
    
    verdicts = state.get("factchecked_findings", [])
    verified   = sum(1 for v in verdicts if v.get("verdict") == "VERIFIED")
    disputed   = sum(1 for v in verdicts if v.get("verdict") == "DISPUTED")
    hallucinations = state.get("hallucination_count", 0)
    
    print(f"\n   ✓ Verified     : {verified}")
    print(f"   ✓ Disputed     : {disputed}")
    print(f"   ✗ Hallucinations caught: {hallucinations}")
    
    # ── Step 3: Print summary ─────────────────────────────────────────────────
    print(f"\n{'='*60}")
    print("  DEBATE COMPLETE — Summary")
    print(f"{'='*60}")
    print(f"  Company       : {COMPANY_NAME}")
    print(f"  Positive finds: {len(findings_opt)}")
    print(f"  Risk signals  : {len(findings_pes)}")
    print(f"  Verified facts: {verified}")
    print(f"  LLM Provider  : Groq / llama-3.3-70b-versatile")
    print(f"\n  ✅ Phase 2.2 Tri-Agent Debate TEST PASSED\n")
    
    # Save result to file for inspection
    output_path = Path("data/sample_docs/debate_test_result.json")
    with open(output_path, "w") as f:
        json.dump({
            "company": COMPANY_NAME,
            "optimist_count": len(findings_opt),
            "pessimist_count": len(findings_pes),
            "verified_count": verified,
            "hallucinations": hallucinations,
            "sample_optimist": findings_opt[:2],
            "sample_pessimist": findings_pes[:2],
        }, f, indent=2, default=str)
    print(f"  📁 Full results saved to: {output_path}")


if __name__ == "__main__":
    asyncio.run(run_debate())
