"""
Agent 4: Collateral Agent
Evaluates security cover for the loan: asset quality, LTV ratios, and enforceability.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

COLLATERAL_PROMPT = """You are a credit analyst evaluating the COLLATERAL dimension of a loan application.
Collateral = security offered to protect lender in case of default.

Indian credit collateral norms:
- LTV (Loan-to-Value): < 60% = very safe, 60-75% = comfortable, 75-85% = stretched, > 85% = risky
- SARFAESI enforceability: charge created = good; no charge = risky
- Primary collateral: hypothecation of business assets, equipment, inventory
- Collateral security: residential/commercial property (prefer < 75% LTV)
- Guarantors: personal guarantee of promoter is standard; corporate guarantee adds strength
- Asset quality: recent valuation, marketability, physical condition
- Depreciation impact: machinery depreciates fast; land/building stable

Scoring (0-100):
90-100: Strong collateral cover, LTV < 60%, liquid assets, SARFAESI charge
70-89: Adequate security, LTV < 75%
50-69: Thin security, LTV 75-85%, limited marketability  
30-49: Over-leveraged assets, stale valuations
0-29: Unsecured or impractical to enforce

Output JSON:
{
  "collateral_score": 68,
  "ltv_pct": 72.5,
  "collateral_types": ["factory land & building", "machinery", "book debts"],
  "estimated_value_cr": 28.0,
  "loan_amount_cr": 20.0,
  "sarfaesi_enforceable": true,
  "personal_guarantee": true,
  "valuation_age_months": 8,
  "key_concerns": ["machinery valuation 1 year old"],
  "key_strengths": ["prime location property"],
  "score_rationale": "...",
  "data_confidence": 0.7
}"""

class CollateralAgent(BaseAgent):
    agent_name = "Collateral Agent"
    agent_layer = "five_cs"

    async def run(self, state: Dict[str, Any]) -> dict:
        company  = state.get("company_name", "Unknown")
        doc_text = state.get("parsed_documents_text", "")
        tnw      = state.get("tnw_cr", "Unknown")
        de_ratio = state.get("de_ratio", "Unknown")

        logger.info(f"[CollateralAgent] Evaluating security cover for: {company}")

        messages = [
            SystemMessage(content=COLLATERAL_PROMPT),
            HumanMessage(content=f"""Company: {company}
Tangible Net Worth: ₹{tnw} Crore | D/E Ratio: {de_ratio}x

Evaluate the collateral offered. Look for:
- Charged assets mentioned in balance sheet notes
- Secured vs unsecured borrowings breakdown
- Guarantees mentioned
- Property/equipment schedules

Annual report / financial statements:
{doc_text[:5000]}

Output the COLLATERAL score JSON.
""")
        ]
        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {"collateral_score": 50}

        score = result.get("collateral_score", 50)
        logger.success(f"[CollateralAgent] Collateral score: {score}/100 | LTV: {result.get('ltv_pct','N/A')}%")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="five_cs_score",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"dimension": "collateral", "score": score, "detail": result},
        )
        return {"collateral_score": score, "collateral_detail": result, "ltv_pct": result.get("ltv_pct")}
