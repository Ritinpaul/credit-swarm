"""
Pessimist Research Agent — hunts red flags, litigation, and fraud signals.
Uses real news, scrapes e-Courts and MCA data for genuine risk intelligence.
"""
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent
from backend.research.news_scraper import NewsScraper
from backend.research.mca_scraper import MCAScraper


PESSIMIST_SYSTEM_PROMPT = """You are a forensic credit risk analyst with a fiduciary duty to find every possible risk.
Your job is to ONLY find and articulate NEGATIVE signals about the company.
You must:
1. Find litigation exposure, regulatory penalties, RBI/SEBI notices
2. Identify weak financial ratios, promoter integrity issues, sector headwinds
3. Detect red flags: related party transactions, auditor qualifications, going concern notes
4. Cite every claim with a source (URL or document reference)
5. For each finding, assign a severity: HIGH / MEDIUM / LOW and confidence 0.0-1.0

Output a structured JSON list of findings, each with:
{
  "title": "Brief title",
  "detail": "Detailed explanation",
  "source": "URL or doc reference",
  "severity": "HIGH",
  "confidence": 0.9,
  "risk_category": "litigation|financial|promoter|regulatory|sector"
}"""


class PessimistAgent(BaseAgent):
    agent_name = "Pessimist Risk Agent"
    agent_layer = "research_swarm"

    def __init__(self):
        super().__init__()
        self.news_scraper = NewsScraper()
        self.mca_scraper  = MCAScraper()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name = state.get("company_name", "Unknown Company")
        doc_text = state.get("parsed_documents_text", "")

        logger.info(f"[Pessimist] Hunting red flags on: {company_name}")

        # 1. Scrape real negative news
        negative_news = await self.news_scraper.search_news(company_name, sentiment="negative")
        news_context = "\n".join([f"- {a['title']}: {a['url']}" for a in negative_news[:5]])

        # 2. MCA data — check company age, charges, defaults
        mca_data = await self.mca_scraper.get_company_info(company_name)
        mca_context = f"""
Company Status: {mca_data.get('status', 'Unknown')}
Active Charges: {len(mca_data.get('charges', []))} charge(s)
Directors Count: {len(mca_data.get('directors', []))}
Recent Director Changes (last 12 months): {mca_data.get('recent_director_changes', 0)}
"""

        messages = [
            SystemMessage(content=PESSIMIST_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

Negative News Found (GENUINE DATA):
{news_context if news_context else "No news articles found."}

MCA21 Company Data (GENUINE DATA):
{mca_context}

Extracted Document Text (Financial Filings — scan for audit qualifications, related-party note, going concern):
{doc_text[:6000]}

Produce a JSON array of ALL risks you can identify with evidence.
""")
        ]

        response = await self.llm.ainvoke(messages)
        raw_content = response.content if hasattr(response, "content") else str(response)
        findings = self._safe_parse_json(raw_content)

        logger.success(f"[Pessimist] Found {len(findings)} risk signals for {company_name}")

        for finding in findings:
            await self.emit_event(
                session_id=state.get("session_id"),
                event_type="debate_message",
                agent_name=self.agent_name,
                agent_layer=self.agent_layer,
                data={"role": "pessimist", "finding": finding},
            )

        return {"pessimist_findings": findings, "pessimist_done": True}
