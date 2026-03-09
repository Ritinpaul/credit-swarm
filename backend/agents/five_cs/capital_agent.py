"""
Agent 3: Capital Agent
Assesses borrower's financial strength and skin-in-the-game.
Key metrics: Debt/Equity ratio, Tangible Net Worth, promoter contribution.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

CAPITAL_PROMPT = """You are a credit analyst evaluating the CAPITAL dimension of a loan application.
Capital = borrower's own financial investment in the business (skin in the game).

Key Indian corporate credit benchmarks:
- Debt/Equity Ratio (D/E): < 2.0x = comfortable, 2-3.5x = moderate, > 3.5x = high leverage
- Tangible Net Worth (TNW): Must be positive and growing; loan should not exceed 4x TNW
- Promoter Contribution: > 30% of project cost = adequate; < 20% = thin equity
- Return on Equity (ROE): > 15% = strong, 10-15% = moderate, < 10% = poor
- Total Outside Liabilities / TNW (TOL/TNW): < 3x = comfortable, > 5x = over-leveraged
- Net Worth Growth: consistent 3-year growth required

Scoring (0-100):
90-100: Strong capital base, low leverage, growing net worth
70-89: Adequate equity, moderate leverage
50-69: Thin equity cushion, elevated leverage
30-49: High leverage, eroding net worth
0-29: Negative net worth, technically insolvent

Output JSON:
{
  "capital_score": 74,
  "de_ratio": 1.8,
  "tangible_net_worth_cr": 45.2,
  "promoter_contribution_pct": 38,
  "roe_pct": 16.5,
  "tol_tnw": 2.3,
  "net_worth_trend": "growing|stable|declining",
  "debt_quantum_vs_tnw": "3.2x TNW - acceptable",
  "key_concerns": [],
  "key_strengths": [],
  "score_rationale": "...",
  "data_confidence": 0.8
}"""

class CapitalAgent(BaseAgent):
    agent_name = "Capital Agent"
    agent_layer = "five_cs"

    async def run(self, state: Dict[str, Any]) -> dict:
        company  = state.get("company_name", "Unknown")
        doc_text = state.get("parsed_documents_text", "")
        capacity = state.get("capacity_detail", {})

        logger.info(f"[CapitalAgent] Assessing capital structure for: {company}")

        cap_ctx = f"Revenue CAGR: {capacity.get('revenue_cagr_pct','?')}% | DSCR: {capacity.get('dscr','?')}"

        messages = [
            SystemMessage(content=CAPITAL_PROMPT),
            HumanMessage(content=f"""Company: {company}

Capacity Agent findings:
{cap_ctx}

Financial statements / balance sheet:
{doc_text[:6000]}

Extract balance sheet items and compute the CAPITAL score.
Output the JSON object.
""")
        ]
        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {"capital_score": 50}

        score = result.get("capital_score", 50)
        logger.success(f"[CapitalAgent] Capital score: {score}/100 | D/E: {result.get('de_ratio','N/A')}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="five_cs_score",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"dimension": "capital", "score": score, "detail": result},
        )
        return {
            "capital_score":  score,
            "capital_detail": result,
            "de_ratio": result.get("de_ratio"),
            "tnw_cr":  result.get("tangible_net_worth_cr"),
        }
