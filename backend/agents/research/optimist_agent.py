"""
Optimist Research Agent — finds growth signals, positive press, and strengths.
Uses real news scraping from Economic Times & Mint for genuine data.
"""
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent
from backend.research.news_scraper import NewsScraper


OPTIMIST_SYSTEM_PROMPT = """You are an optimistic credit research analyst.
Your job is to ONLY find and articulate POSITIVE signals about the company.
You must:
1. Find growth opportunities, strong financials, good management track record
2. Identify positive news, industry tailwinds, and competitive advantages  
3. Cite every claim with a source (URL or document reference)
4. For each finding, assign a confidence score from 0.0 to 1.0

Output a structured JSON list of findings, each with:
{
  "title": "Brief title",
  "detail": "Detailed explanation",
  "source": "URL or doc reference",
  "confidence": 0.85,
  "positive_impact": "How this helps creditworthiness"
}"""


class OptimistAgent(BaseAgent):
    agent_name = "Optimist Research Agent"
    agent_layer = "research_swarm"

    def __init__(self):
        super().__init__()
        self.scraper = NewsScraper()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name = state.get("company_name", "Unknown Company")
        doc_text = state.get("parsed_documents_text", "")

        logger.info(f"[Optimist] Searching for positive signals on: {company_name}")

        # 1. Scrape real news for genuine data
        news_articles = await self.scraper.search_news(company_name, sentiment="positive")
        news_context = "\n".join([f"- {a['title']}: {a['url']}" for a in news_articles[:5]])

        # 2. Build prompt with real scraped context
        messages = [
            SystemMessage(content=OPTIMIST_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

Recent Positive News Found (GENUINE DATA):
{news_context if news_context else "No news articles found."}

Extracted Document Text (Financial Filings):
{doc_text[:6000]}

Produce a JSON array of all positive findings you can substantiate with evidence.
""")
        ]

        response = await self.llm.ainvoke(messages)
        raw_content = response.content if hasattr(response, "content") else str(response)

        # Parse JSON gracefully
        findings = self._safe_parse_json(raw_content)

        logger.success(f"[Optimist] Found {len(findings)} positive signals for {company_name}")

        # Stream each finding to the React frontend via WebSocket
        for finding in findings:
            await self.emit_event(
                session_id=state.get("session_id"),
                event_type="debate_message",
                agent_name=self.agent_name,
                agent_layer=self.agent_layer,
                data={"role": "optimist", "finding": finding},
            )

        return {"optimist_findings": findings, "optimist_done": True}
