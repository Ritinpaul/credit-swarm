"""
Agent 9: ESG Risk Agent
Scans for Environmental, Social, and Governance risks using news scraping
and data from Sustainalytics/MSCI proxies via public data.
Checks pollution violations, labour disputes, governance lapses.
"""
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent
from backend.research.news_scraper import NewsScraper


ESG_SYSTEM_PROMPT = """You are an ESG (Environmental, Social, Governance) risk analyst for credit underwriting.
Analyze the company for ESG risks that could materially impact creditworthiness.

Look for:
ENVIRONMENTAL: pollution violations, NGT penalties, CPCB orders, mining disputes, water/air quality violations
SOCIAL: labour disputes, strike records, child labour allegations, community displacement, POSH violations  
GOVERNANCE: related party transactions, promoter pledging, audit qualifications, board composition, whistleblower cases

For each ESG finding, output a JSON object:
{
  "esg_dimension": "E|S|G",
  "issue": "Brief issue name",
  "detail": "Detailed description",
  "regulatory_body": "NGT|CPCB|Labour Dept|SEBI|MCA|etc.",
  "severity": "HIGH|MEDIUM|LOW",
  "financial_impact": "How this affects loan recovery or repayment capacity",
  "source": "URL or document reference",
  "confidence": 0.85
}
Output a JSON array of ALL ESG findings."""


class ESGRiskAgent(BaseAgent):
    agent_name = "ESG Risk Agent"
    agent_layer = "specialist"

    def __init__(self):
        super().__init__()
        self.scraper = NewsScraper()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name = state.get("company_name", "Unknown")
        doc_text = state.get("parsed_documents_text", "")

        logger.info(f"[ESGRiskAgent] Scanning ESG risks for: {company_name}")

        # Scrape ESG-specific news
        esg_queries = [
            f"{company_name} pollution fine penalty NGT CPCB",
            f"{company_name} labour dispute strike",
            f"{company_name} corporate governance SEBI notice",
        ]
        all_news = []
        for q in esg_queries:
            articles = await self.scraper.search_news(q, max_results=3)
            all_news.extend(articles)

        news_ctx = "\n".join([f"- {a['title']} ({a.get('source','')}) → {a['url']}" for a in all_news[:10]])

        # Also look in the document for ESG disclosures (BRSR sections in Indian annual reports)
        brsr_snippet = ""
        if "brsr" in doc_text.lower() or "sustainability" in doc_text.lower():
            idx = max(doc_text.lower().find("brsr"), doc_text.lower().find("sustainability"))
            brsr_snippet = doc_text[max(0, idx-100):idx+3000]

        messages = [
            SystemMessage(content=ESG_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

ESG-related news (REAL from web):
{news_ctx or "No ESG news found."}

BRSR / Sustainability Disclosure in annual report:
{brsr_snippet[:3000] if brsr_snippet else "Not found in document."}

Annual Report text excerpt (check for audit qualifications, related party notes):
{doc_text[:4000]}

Output ESG risk findings as JSON array.
""")
        ]

        response = await self.llm.ainvoke(messages)
        findings = self._safe_parse_json(response.content)

        # Compute an ESG score: 100 - (HIGH * 20 + MEDIUM * 10 + LOW * 5)
        high   = sum(1 for f in findings if f.get("severity") == "HIGH")
        medium = sum(1 for f in findings if f.get("severity") == "MEDIUM")
        low    = sum(1 for f in findings if f.get("severity") == "LOW")
        esg_score = max(0, 100 - (high * 20 + medium * 10 + low * 5))

        logger.success(f"[ESGRiskAgent] {len(findings)} ESG issues found | Score: {esg_score}/100")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="agent_finding",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"esg_findings": findings, "esg_score": esg_score, "breakdown": {"high": high, "medium": medium, "low": low}},
        )

        return {
            "esg_findings": findings,
            "esg_score": esg_score,
            "esg_done": True,
        }
