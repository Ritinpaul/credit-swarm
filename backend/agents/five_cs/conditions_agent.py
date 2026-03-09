"""
Agent 5: Conditions Agent
Evaluates the macro-economic and sector-level environment for the loan.
Uses real RBI circulars, sector NPA data, and policy analysis.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

CONDITIONS_PROMPT = """You are a credit analyst evaluating the CONDITIONS dimension of a loan application.
Conditions = external environment affecting repayment capacity.

Assess:
1. SECTOR CONDITIONS: Industry NPA rates, sector tailwinds/headwinds, supply chain risks
2. MACRO CONDITIONS: RBI policy stance (accommodative/neutral/tightening), inflation, GDP growth
3. REGULATORY: Recent RBI circulars impacting the sector, GST regime changes, sector policy shifts
4. COMPETITIVE: Market share trends, new entrants, commodity price risks
5. GEOPOLITICAL: Export exposure, FX risk if applicable

India macro context (March 2026):
- RBI repo rate: 6.25% (currently in easing cycle)
- India GDP growth: ~7.2% (FY25 estimate)
- CPI Inflation: ~4.5% (within RBI target band)
- Credit growth system-wide: ~14% YoY

Scoring (0-100):
85-100: Strong tailwinds, supportive policy, stable sector
65-84: Moderate conditions, neutral environment
45-64: Mixed conditions, some headwinds
25-44: Challenging macro, sector stress
0-24: Severely adverse conditions

Output JSON:
{
  "conditions_score": 71,
  "sector": "Manufacturing - Auto Components",
  "sector_npa_benchmark_pct": 2.8,
  "macro_assessment": "Supportive — RBI in easing cycle, India growth on track",
  "key_tailwinds": ["PLI scheme beneficiary", "rising auto demand"],
  "key_headwinds": ["raw material inflation", "global slowdown risk"],
  "rbi_regulatory_risk": "LOW|MEDIUM|HIGH",
  "loan_purpose_alignment": "Working capital for existing operations - standard",
  "score_rationale": "...",
  "data_confidence": 0.85
}"""

class ConditionsAgent(BaseAgent):
    agent_name = "Conditions Agent"
    agent_layer = "five_cs"

    async def run(self, state: Dict[str, Any]) -> dict:
        company      = state.get("company_name", "Unknown")
        doc_text     = state.get("parsed_documents_text", "")
        sector_data  = state.get("sector_analysis", {})
        esg_score    = state.get("esg_score", 50)

        logger.info(f"[ConditionsAgent] Evaluating macro and sector conditions for: {company}")

        sector_ctx = f"""
Sector: {sector_data.get('sector', 'Unknown')}
Sector NPA: {sector_data.get('sector_npa_pct', '?')}% (RBI FSR)
Tailwinds: {sector_data.get('tailwinds', [])}
Headwinds: {sector_data.get('headwinds', [])}
Recent RBI circulars: {sector_data.get('recent_rbi_circulars', [])}
ESG score: {esg_score}/100
"""
        messages = [
            SystemMessage(content=CONDITIONS_PROMPT),
            HumanMessage(content=f"""Company: {company}

Sector Analysis (from Sector Stress Agent):
{sector_ctx}

Annual report market/business overview section:
{doc_text[:4000]}

Evaluate macro and sector CONDITIONS. Output the JSON object.
""")
        ]
        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {"conditions_score": 55}

        score = result.get("conditions_score", 55)
        logger.success(f"[ConditionsAgent] Conditions score: {score}/100")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="five_cs_score",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"dimension": "conditions", "score": score, "detail": result},
        )
        return {"conditions_score": score, "conditions_detail": result}
