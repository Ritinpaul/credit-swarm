"""
Agent 10: AML / KYC Agent
Checks for Anti-Money Laundering signals, Politically Exposed Persons (PEP),
sanctions list exposure, shell company patterns, and suspicious fund flows.
"""
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent
from backend.research.news_scraper import NewsScraper


AML_SYSTEM_PROMPT = """You are an AML/KYC specialist and financial crime analyst.
Your role is to detect money laundering signals, PEP exposure, and shell company patterns in corporate credit applications.

Check for:
PEP/SANCTIONS: Politically Exposed Persons in directorship, OFAC/UN sanctions exposure, Interpol red notices
SHELL COMPANY PATTERNS: directors common to 50+ companies, registered at CA offices, inconsistent revenue vs transactions
FUND FLOW ANOMALIES: sudden large fund inflows before filing, round-number transactions, offshore routing
ADVERSE MEDIA: ED/CBI/SFIO/Income Tax raids, hawala links, benami property notices
FINANCIAL CRIME INDICATORS: layering through subsidiaries, trade-based money laundering, circular fund flows

For each AML signal, output:
{
  "signal_type": "PEP|SANCTIONS|SHELL|FUND_FLOW|ADVERSE_MEDIA|LAYERING",
  "description": "Detailed description of the suspicious pattern",
  "risk_level": "CRITICAL|HIGH|MEDIUM|LOW",
  "regulatory_implication": "Impact on RBI KYC Master Direction compliance",
  "source": "URL or document reference",
  "confidence": 0.9
}
Output a JSON array of all AML signals found (empty array if clean)."""


class AMLKYCAgent(BaseAgent):
    agent_name = "AML / KYC Agent"
    agent_layer = "specialist"

    def __init__(self):
        super().__init__()
        self.scraper = NewsScraper()

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name     = state.get("company_name", "Unknown")
        doc_text         = state.get("parsed_documents_text", "")
        verified_findings = state.get("verified_findings", [])
        mca_data         = state.get("mca_data", {})

        logger.info(f"[AMLKYCAgent] Running AML/KYC checks for: {company_name}")

        # Search for adverse media (ED, CBI, IT raids)
        aml_news = await self.scraper.search_news(
            f"{company_name} ED raid SFIO CBI Income Tax investigation hawala"
        )
        news_ctx = "\n".join([f"- {a['title']}: {a['url']}" for a in aml_news[:6]])

        # Shell company indicators from MCA data
        mca_ctx = f"""
Directors count: {len(mca_data.get('directors', []))}
Active charges: {len(mca_data.get('charges', []))}
Recent director changes: {mca_data.get('recent_director_changes', 0)}
Company status: {mca_data.get('status', 'Unknown')}
"""
        # Previous verified risk findings as context
        risk_context = "\n".join([
            f"- {f.get('claim','')}" 
            for f in verified_findings 
            if f.get("final_impact") == "negative"
        ][:5])

        messages = [
            SystemMessage(content=AML_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

Adverse media (REAL data):
{news_ctx or "No adverse media found."}

MCA21 Company Profile:
{mca_ctx}

Previously verified risk findings:
{risk_context or "(none)"}

Annual Report / Financial Document (look for related party, offshore transactions):
{doc_text[:5000]}

Output AML/KYC risk signals as JSON array.
""")
        ]

        response = await self.llm.ainvoke(messages)
        signals = self._safe_parse_json(response.content)

        critical = sum(1 for s in signals if s.get("risk_level") == "CRITICAL")
        high     = sum(1 for s in signals if s.get("risk_level") == "HIGH")

        logger.success(f"[AMLKYCAgent] {len(signals)} AML signals | CRITICAL: {critical} | HIGH: {high}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="agent_finding",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"aml_signals": signals, "critical_count": critical, "high_count": high},
        )

        # If any CRITICAL signal → flag for mandatory review
        mandatory_review = critical > 0

        return {
            "aml_signals": signals,
            "aml_critical_count": critical,
            "aml_mandatory_review": mandatory_review,
            "aml_done": True,
        }
