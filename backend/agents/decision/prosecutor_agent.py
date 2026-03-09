"""
Prosecutor Agent — Decision Committee Layer
Constructs the strongest possible case for REJECTING the loan.
Citing every risk factor with source references.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

PROSECUTOR_PROMPT = """You are a PROSECUTOR in a credit committee hearing. Your role:
1. Build the STRONGEST possible case for REJECTING this loan
2. Cite EVERY risk factor found by previous agents
3. Reference specific data points (AML signals, forensic anomalies, low scores)
4. Be objective — only raise issues that are genuinely present in the data
5. Quantify risks where possible (e.g., "DSCR of 1.1 is 27% below our 1.5x benchmark")

Structure your brief as:
{
  "prosecution_summary": "One paragraph executive summary of rejection case",
  "critical_risks": [
    {"risk": "description", "severity": "CRITICAL|HIGH|MEDIUM", "evidence": "specific data", "source": "agent name"}
  ],
  "five_cs_weaknesses": {
    "character": "issues or NONE",
    "capacity": "issues or NONE",
    "capital": "issues or NONE",
    "collateral": "issues or NONE",
    "conditions": "issues or NONE"
  },
  "financial_stress_indicators": ["list of specific financial red flags"],
  "recommended_action": "REJECT|CONDITIONAL|ESCALATE",
  "confidence_in_rejection": 0.72
}"""


class ProsecutorAgent(BaseAgent):
    agent_name = "Prosecutor Agent"
    agent_layer = "decision"

    async def run(self, state: Dict[str, Any]) -> dict:
        company = state.get("company_name", "Unknown")
        logger.info(f"[ProsecutorAgent] Building rejection case for: {company}")

        # Aggregate all risk intelligence
        aml_signals     = state.get("aml_signals", [])
        forensic        = state.get("forensic_findings", [])
        phoenix         = state.get("phoenix_companies", [])
        esg_score       = state.get("esg_score", 60)
        sector_data     = state.get("sector_analysis", {})
        scoring_result  = state.get("scoring_result", {})
        five_cs         = {
            "character":  state.get("character_score", 50),
            "capacity":   state.get("capacity_score", 50),
            "capital":    state.get("capital_score", 50),
            "collateral": state.get("collateral_score", 50),
            "conditions": state.get("conditions_score", 55),
        }

        # Build evidence summary
        critical_aml    = [s for s in aml_signals if s.get("risk_level") == "CRITICAL"]
        critical_forensic = [f for f in forensic if f.get("severity") == "CRITICAL"]

        messages = [
            SystemMessage(content=PROSECUTOR_PROMPT),
            HumanMessage(content=f"""Company: {company}

=== FIVE Cs SCORES ===
Character:  {five_cs['character']}/100
Capacity:   {five_cs['capacity']}/100
Capital:    {five_cs['capital']}/100
Collateral: {five_cs['collateral']}/100
Conditions: {five_cs['conditions']}/100
Overall:    {scoring_result.get('overall_score', 'N/A')}/100

=== ML SCORING ===
Probability of Default: {scoring_result.get('probability_of_default', 'N/A')}
Credit Grade: {scoring_result.get('credit_grade', 'N/A')}
Total Score Adjustments: {scoring_result.get('total_adjustment', 0)}
Adjustment Breakdown: {scoring_result.get('adjustment_breakdown', [])}

=== AML/KYC RISKS ===
Total AML signals: {len(aml_signals)} | CRITICAL: {len(critical_aml)}
AML Mandatory Review: {state.get('aml_mandatory_review', False)}
Phoenix Company Alerts: {len(phoenix)} - {phoenix[:2]}

=== FORENSIC FINDINGS ===
Total issues: {len(forensic)} | CRITICAL: {len(critical_forensic)}
Benford's Law: {state.get('benfords_result', {}).get('result', 'N/A')}
Critical findings: {critical_forensic[:3]}

=== ESG & SECTOR ===
ESG Score: {esg_score}/100
Sector NPA: {sector_data.get('sector_npa_pct', 'N/A')}%
Sector Headwinds: {sector_data.get('headwinds', [])}

=== FACTCHECKER ===
Hallucinations detected: {state.get('hallucination_count', 0)}

Build the PROSECUTION BRIEF in JSON format. Be precise and evidence-based.""")
        ]

        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {
            "prosecution_summary": "Unable to generate prosecution brief",
            "critical_risks": [],
            "recommended_action": "ESCALATE",
            "confidence_in_rejection": 0.5,
        }

        logger.success(f"[ProsecutorAgent] Brief complete | Risks: {len(result.get('critical_risks', []))}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="decision_committee",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"stage": "prosecution", "recommendation": result.get("recommended_action")},
        )
        return {
            "prosecution_brief": result.get("prosecution_summary", ""),
            "prosecution_detail": result,
        }
