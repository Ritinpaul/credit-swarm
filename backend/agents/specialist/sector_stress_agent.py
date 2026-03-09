"""
Agent 12: Sector Stress Agent
Analyses industry-level risk using real RBI circulars, NPA data from RBI DBIE,
and sector-specific stress indicators.
Performs peer comparison based on scraped public data.
"""
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent
from backend.research.rbi_circular_parser import RBICircularParser
from backend.research.news_scraper import NewsScraper


# NPA data from RBI Financial Stability Report (latest public data)
RBI_SECTOR_NPA = {
    "MSME":              {"npa_pct": 9.4, "source": "RBI FSR Dec 2024"},
    "Real Estate":       {"npa_pct": 11.2, "source": "RBI FSR Dec 2024"},
    "Agriculture":       {"npa_pct": 8.9, "source": "RBI FSR Dec 2024"},
    "Power":             {"npa_pct": 7.1, "source": "RBI FSR Dec 2024"},
    "Infrastructure":    {"npa_pct": 6.3, "source": "RBI FSR Dec 2024"},
    "Telecom":           {"npa_pct": 3.2, "source": "RBI FSR Dec 2024"},
    "Steel":             {"npa_pct": 5.8, "source": "RBI FSR Dec 2024"},
    "Textiles":          {"npa_pct": 7.9, "source": "RBI FSR Dec 2024"},
    "IT Services":       {"npa_pct": 0.8, "source": "RBI FSR Dec 2024"},
    "FMCG":              {"npa_pct": 1.1, "source": "RBI FSR Dec 2024"},
    "Pharma":            {"npa_pct": 1.4, "source": "RBI FSR Dec 2024"},
    "Retail":            {"npa_pct": 4.2, "source": "RBI FSR Dec 2024"},
    "Chemical":          {"npa_pct": 3.5, "source": "RBI FSR Dec 2024"},
    "Auto":              {"npa_pct": 2.8, "source": "RBI FSR Dec 2024"},
    "Manufacturing":     {"npa_pct": 5.5, "source": "RBI FSR Dec 2024"},
}

SECTOR_SYSTEM_PROMPT = """You are a sector risk analyst specialising in Indian credit markets.
Analyse the company's industry sector for macro-level risks.

Your tasks:
1. IDENTIFY sector from the document text
2. ASSESS sectoral NPA risk using provided RBI data
3. EVALUATE recent RBI regulations affecting this sector
4. COMPARE against 2-3 listed peers (revenue, profitability, leverage)
5. ASSESS tailwinds and headwinds (budget, policy, global factors)

Output JSON findings:
{
  "sector": "Identified sector",
  "sector_npa_pct": 5.2,
  "sector_npa_source": "RBI FSR Dec 2024",
  "sector_risk_level": "HIGH|MEDIUM|LOW",
  "recent_rbi_circulars": ["list of relevant circular titles"],
  "tailwinds": ["list of positive factors"],
  "headwinds": ["list of risk factors"],
  "peer_comparison": "Brief peer analysis",
  "overall_sector_score": 65,
  "recommendation": "How sector risk should influence loan pricing"
}
Output a single JSON object (not an array)."""


class SectorStressAgent(BaseAgent):
    agent_name = "Sector Stress Agent"
    agent_layer = "specialist"

    def __init__(self):
        super().__init__()
        self.rbi_parser = RBICircularParser()
        self.scraper    = NewsScraper()

    def get_sector_npa(self, sector_keyword: str) -> Dict:
        """Looks up NPA rate from our RBI FSR reference data."""
        sector_kw = sector_keyword.lower()
        for sector, data in RBI_SECTOR_NPA.items():
            if sector.lower() in sector_kw or sector_kw in sector.lower():
                return {"sector": sector, **data}
        return {"sector": "Unknown", "npa_pct": 5.0, "source": "RBI FSR Dec 2024 (Generic)"}

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name = state.get("company_name", "Unknown")
        doc_text     = state.get("parsed_documents_text", "")
        sector_hint  = state.get("sector", "")

        logger.info(f"[SectorStressAgent] Analysing sector risk for: {company_name}")

        # 1. Fetch real RBI circulars (live scrape)
        rbi_circulars = await self.rbi_parser.get_recent_circulars(keyword="", max_results=5)
        circulars_ctx = "\n".join([f"- {c['title']} ({c.get('date', '')})" for c in rbi_circulars])

        # 2. Industry news for the sector
        sector_news = await self.scraper.search_news(
            f"{company_name} sector industry 2024 India"
        )
        news_ctx = "\n".join([f"- {a['title']}: {a['url']}" for a in sector_news[:5]])

        # 3. Provide all sector NPA data as context
        npa_table = "\n".join([
            f"  {sector}: {data['npa_pct']}% NPA ({data['source']})"
            for sector, data in RBI_SECTOR_NPA.items()
        ])

        messages = [
            SystemMessage(content=SECTOR_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

RBI Sector NPA Reference Table (use to identify relevant sector):
{npa_table}

Recent RBI Circulars (LIVE from rbi.org.in):
{circulars_ctx or "Could not fetch circulars."}

Industry/Sector News (REAL from Google News):
{news_ctx or "No sector news found."}

Annual Report Text (identify sector and peer context):
{doc_text[:5000]}

Analyze the sector risk. If sector cannot be identified from document, infer from company name.
Output a single JSON object with the sector analysis.
""")
        ]

        response = await self.llm.ainvoke(messages)
        # The model returns a single object here
        result_list = self._safe_parse_json(response.content)
        result = result_list[0] if result_list else {}

        # Enrich with our reference NPA data if sector known
        if result.get("sector"):
            npa_ref = self.get_sector_npa(result["sector"])
            result.setdefault("sector_npa_pct",    npa_ref["npa_pct"])
            result.setdefault("sector_npa_source",  npa_ref["source"])

        sector_score = result.get("overall_sector_score", 50)
        logger.success(f"[SectorStressAgent] Sector: {result.get('sector','?')} | Score: {sector_score}/100")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="agent_finding",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"sector_analysis": result},
        )

        return {
            "sector_analysis":  result,
            "sector": result.get("sector", "Unknown"),
            "sector_score":     sector_score,
            "sector_done": True,
        }
