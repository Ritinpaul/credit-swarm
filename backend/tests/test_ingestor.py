"""
Phase 1 Tests — PDF Annual Report Parser
Tests the pdf_parser.py against 3 real India corporate annual reports downloaded from BSE.
Run: `python -m pytest backend/tests/test_ingestor.py -v`
"""
import asyncio
import json
import sys
from pathlib import Path

# Ensure the root project is on the path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pytest
from backend.ingestor.pdf_parser import PDFParser

REPORTS_DIR = Path("data/sample_docs/annual_reports")

REPORT_FILES = {
    "infosys":          REPORTS_DIR / "infosys_ar_2024.pdf",
    "hdfc_bank":        REPORTS_DIR / "hdfc_bank_ar_2024.pdf",
    "adani_enterprises": REPORTS_DIR / "adani_enterprises_ar_2024.pdf",
}


@pytest.fixture(scope="module")
def parser():
    return PDFParser()


@pytest.mark.parametrize("company,pdf_path", list(REPORT_FILES.items()))
def test_pdf_exists(company, pdf_path):
    """File was downloaded from BSE."""
    assert pdf_path.exists(), f"Missing PDF for {company}: {pdf_path}"
    size_mb = pdf_path.stat().st_size / 1_048_576
    print(f"\n  ✓ {company}: {size_mb:.1f} MB")
    assert size_mb > 0.1, f"PDF for {company} is suspiciously small (<100KB)"


@pytest.mark.parametrize("company,pdf_path", list(REPORT_FILES.items()))
def test_pdf_parser_returns_content(parser, company, pdf_path):
    """Parser successfully extracts text from the PDF."""
    if not pdf_path.exists():
        pytest.skip(f"PDF not available for {company}")
    
    result = parser.parse_document(pdf_path)
    
    print(f"\n[{company}]")
    print(f"  Chars extracted : {len(result.get('markdown_content', ''))}")
    print(f"  Tables found    : {result.get('tables_count', 0)}")
    print(f"  Fallback used   : {result.get('fallback_used', False)}")
    
    assert "markdown_content" in result, "Parser did not return markdown_content"
    assert len(result["markdown_content"]) > 500, "Extracted text too short — parsing may have failed"


@pytest.mark.parametrize("company,pdf_path", list(REPORT_FILES.items()))
def test_financial_keywords_found(parser, company, pdf_path):
    """
    The extracted text should contain typical financial keywords found in Indian annual reports.
    This validates that Docling is reading the right content (not junk/metadata).
    """
    if not pdf_path.exists():
        pytest.skip(f"PDF not available for {company}")
    
    result = parser.parse_document(pdf_path)
    text = result.get("markdown_content", "").lower()
    
    financial_keywords = ["revenue", "crore", "profit", "balance", "equity"]
    found = [kw for kw in financial_keywords if kw in text]
    
    print(f"\n[{company}] Keywords found: {found}")
    assert len(found) >= 2, (
        f"Only {len(found)} financial keywords found in {company} report. "
        f"Parser may not be reading the right pages."
    )


@pytest.mark.asyncio
@pytest.mark.parametrize("company,pdf_path", list(REPORT_FILES.items()))
async def test_llm_financial_extraction(parser, company, pdf_path):
    """
    Tests the async LLM extraction of key financials (Revenue, EBITDA, PAT).
    This validates the full pipeline: Docling → text → Groq/Gemini LLM → financials.
    """
    if not pdf_path.exists():
        pytest.skip(f"PDF not available for {company}")
    
    result = parser.parse_document(pdf_path)
    text   = result.get("markdown_content", "")[:8000]
    
    extraction = await parser.extract_financial_summary(text)
    
    print(f"\n[{company}] LLM Extraction: {json.dumps(extraction, indent=2)[:300]}")
    assert isinstance(extraction, dict), "LLM extraction should return a dict"
    assert "raw_llm_extraction" in extraction, "Extraction should have raw_llm_extraction key"
    assert len(extraction["raw_llm_extraction"]) > 10, "LLM returned empty response"
