"""
Primary Insight Portal — Credit Officer Qualitative Notes
Allows credit officers to input primary observations about the borrower.
These notes are processed by LLM and fed into the risk scoring pipeline.
"""
from typing import Any, Dict, List, Optional
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent


INSIGHT_SYSTEM_PROMPT = """You are a senior credit risk analyst processing qualitative inputs from a credit officer
who has met with the borrower in person and gathered primary observations.

Your task: Analyse the credit officer's notes and:
1. Extract key qualitative risk flags or green flags
2. Validate or contradict findings from the automated analysis
3. Assign a Primary Insight Score adjustment (-30 to +30) that modifies the automated score
4. Categorize each insight by type and impact

Output a JSON object:
{
  "key_observations": [
    {
      "observation": "...",
      "type": "MANAGEMENT_QUALITY|OPERATIONS|MARKET|COLLATERAL|PROMOTER|OTHER",
      "impact": "POSITIVE|NEGATIVE|NEUTRAL",
      "score_adjustment": +5
    }
  ],
  "overall_note": "Summarize the credit officer's qualitative assessment",
  "score_adjustment": -10,
  "confidence_in_notes": 0.85,
  "flags_validated_by_notes": ["list of automated findings confirmed by primary"],
  "flags_contradicted_by_notes": ["list of automated findings contradicted"]
}"""


class PrimaryInsightPortal(BaseAgent):
    agent_name = "Primary Insight Portal"
    agent_layer = "meta"

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name    = state.get("company_name", "Unknown")
        officer_notes   = state.get("credit_officer_notes", "")
        automated_risks = state.get("pessimist_findings", [])
        verified        = state.get("verified_findings", [])

        if not officer_notes.strip():
            logger.info(f"[PrimaryInsightPortal] No credit officer notes provided for {company_name}")
            return {
                "primary_insight_adjustment": 0,
                "primary_insights": [],
                "primary_insight_done": True,
            }

        logger.info(f"[PrimaryInsightPortal] Processing credit officer notes for: {company_name}")

        auto_findings_ctx = "\n".join([
            f"- [{f.get('verdict','?')}] {f.get('claim','')}"
            for f in verified[:5]
        ])

        messages = [
            SystemMessage(content=INSIGHT_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

Credit Officer's Primary Observations:
{officer_notes}

Automated Analysis Findings (for comparison):
{auto_findings_ctx or "(No automated findings yet)"}

Process these notes and output the JSON analysis.
""")
        ]

        response = await self.llm.ainvoke(messages)
        result_list = self._safe_parse_json(response.content)
        result = result_list[0] if isinstance(result_list, list) and result_list else {}

        adjustment = result.get("score_adjustment", 0)
        logger.success(f"[PrimaryInsightPortal] Score adjustment: {adjustment:+.0f}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="agent_finding",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"primary_insights": result, "score_adjustment": adjustment},
        )

        return {
            "primary_insight_adjustment": adjustment,
            "primary_insights": result,
            "primary_insight_done": True,
        }
