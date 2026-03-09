"""
Agent 2: Capacity Agent
Measures borrower's ability to service debt through financial ratios.
Key metrics: DSCR, ICR, Revenue CAGR, EBITDA margins, Working Capital cycle.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

CAPACITY_PROMPT = """You are a credit analyst evaluating the CAPACITY dimension of a loan application.
Capacity = borrower's ability to service debt from operating cash flows.

Key Indian corporate credit benchmarks:
- DSCR (Debt Service Coverage Ratio): > 1.5x = good, < 1.2x = concern, < 1.0x = critical
- ICR (Interest Coverage Ratio): > 3x = healthy, < 2x = stress, < 1.5x = distress
- Revenue CAGR (3-year): > 15% = excellent, 8-15% = good, <5% = stagnant
- EBITDA Margin: > 20% = strong, 10-20% = moderate, <10% = thin
- Current Ratio: > 1.5 = comfortable, < 1.0 = liquidity risk
- Net Working Capital Cycle: < 90 days = efficient, > 180 days = capital-intensive

Scoring (0-100):
90-100: All ratios excellent, strong growth
70-89: Most ratios healthy, minor concerns
50-69: Mixed signals, some stress indicators
30-49: Multiple metrics below benchmark
0-29: Severe distress, debt servicing at risk

Extract actual numbers from the document where possible. If not found, estimate from context.

Output JSON:
{
  "capacity_score": 78,
  "dscr": 1.8,
  "icr": 4.2,
  "revenue_cagr_pct": 18.5,
  "ebitda_margin_pct": 22.3,
  "current_ratio": 1.9,
  "wcap_cycle_days": 65,
  "revenue_trend": "accelerating|stable|declining",
  "cash_flow_quality": "strong|moderate|weak",
  "key_concerns": [],
  "key_strengths": [],
  "score_rationale": "...",
  "data_confidence": 0.85
}"""

class CapacityAgent(BaseAgent):
    agent_name = "Capacity Agent"
    agent_layer = "five_cs"

    async def run(self, state: Dict[str, Any]) -> dict:
        company  = state.get("company_name", "Unknown")
        doc_text = state.get("parsed_documents_text", "")
        forensic = state.get("forensic_findings", [])
        sector   = state.get("sector_analysis", {})

        logger.info(f"[CapacityAgent] Computing debt servicing capacity for: {company}")

        # Use forensic findings as cross-reference
        forensic_ctx = "\n".join([
            f"- {f.get('test_name','?')}: {f.get('finding','')}"
            for f in forensic[:4]
        ])

        messages = [
            SystemMessage(content=CAPACITY_PROMPT),
            HumanMessage(content=f"""Company: {company}
Sector NPA Benchmark: {sector.get('sector_npa_pct', 'Unknown')}% (RBI FSR data)

Forensic analysis cross-reference:
{forensic_ctx or "None available"}

Financial statements and annual report:
{doc_text[:6000]}

Extract all financial ratios and compute the CAPACITY score. Show your calculations.
Output the JSON object.
""")
        ]
        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {"capacity_score": 50}

        score = result.get("capacity_score", 50)
        logger.success(f"[CapacityAgent] Capacity score: {score}/100 | DSCR: {result.get('dscr','N/A')}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="five_cs_score",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"dimension": "capacity", "score": score, "detail": result},
        )
        return {
            "capacity_score":  score,
            "capacity_detail": result,
            "dscr": result.get("dscr"),
            "icr":  result.get("icr"),
            "revenue_cagr": result.get("revenue_cagr_pct"),
        }
