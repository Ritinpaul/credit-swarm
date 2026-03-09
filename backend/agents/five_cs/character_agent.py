"""
Agent 1: Character Agent
Assesses promoter integrity, litigation history, and management track record.
This is the most subjective but highest-weight factor in Indian SME credit.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent
from backend.research.news_scraper import NewsScraper
from backend.research.ecourts_scraper import ECourtsScraper

CHARACTER_PROMPT = """You are a credit analyst evaluating the CHARACTER dimension of a loan application.
Character = promoter integrity + management quality + regulatory compliance history + litigation exposure.

Score 0-100 where:
100 = Exemplary track record, zero litigation, praised management
70  = Minor issues, manageable litigation, competent management  
50  = Moderate concerns, some regulatory issues
30  = Serious concerns, active litigation, fraud allegations
0   = Evidence of fraud, criminal cases, deliberate default history

For Indian SME/corporate credit, key character signals:
- Wilful defaulter status (CIBIL / RBI list)
- CIBIL score of key promoters (target > 750)
- Litigation: criminal vs civil, settled vs pending
- Related party transaction quality
- Director disqualification under Companies Act
- Past company performance (promoter's other ventures)
- Press/media reputation

Output JSON:
{
  "character_score": 72,
  "wilful_defaulter": false,
  "litigation_summary": "2 civil cases pending, 0 criminal",
  "management_assessment": "Experienced 15-year track record in manufacturing",
  "cibil_proxy": "Good (inferred from clean repayment history)",
  "key_concerns": ["concentration risk - single promoter family"],
  "key_strengths": ["clean 10-year banking relationship", "no regulatory penalties"],
  "score_rationale": "Explanation of the score",
  "data_confidence": 0.8
}"""

class CharacterAgent(BaseAgent):
    agent_name = "Character Agent"
    agent_layer = "five_cs"

    def __init__(self):
        super().__init__()
        self.news  = NewsScraper()
        self.courts = ECourtsScraper()

    async def run(self, state: Dict[str, Any]) -> dict:
        company = state.get("company_name", "Unknown")
        doc_text = state.get("parsed_documents_text", "")
        verified = state.get("verified_findings", [])

        logger.info(f"[CharacterAgent] Evaluating promoter integrity for: {company}")

        # Real-time adverse media
        fraud_news = await self.news.search_news(f"{company} promoter fraud default wilful court", sentiment="negative")
        news_ctx = "\n".join([f"- {a['title']}: {a['url']}" for a in fraud_news[:5]])

        # eCourts litigation lookup
        cases = await self.courts.search_cases(company)
        courts_ctx = "\n".join([str(c) for c in cases[:3]])

        # Risk flags from earlier agents
        aml_flags  = state.get("aml_signals", [])
        phoenix    = state.get("phoenix_companies", [])

        messages = [
            SystemMessage(content=CHARACTER_PROMPT),
            HumanMessage(content=f"""Company: {company}

Adverse Media (LIVE):
{news_ctx or "No adverse media found"}

eCourts Cases:
{courts_ctx or "No cases found"}

AML/Fraud Signals from earlier agents:
{len(aml_flags)} AML signals, CRITICAL: {sum(1 for s in aml_flags if s.get('risk_level')=='CRITICAL')}
Phoenix company alerts: {len(phoenix)}

Annual report (scan for related party, director disclosures):
{doc_text[:4000]}

Score this company's CHARACTER. Output the JSON object.
""")
        ]
        resp = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {"character_score": 50, "score_rationale": "Unable to parse"}

        score = result.get("character_score", 50)
        logger.success(f"[CharacterAgent] Character score: {score}/100")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="five_cs_score",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"dimension": "character", "score": score, "detail": result},
        )
        return {"character_score": score, "character_detail": result}
