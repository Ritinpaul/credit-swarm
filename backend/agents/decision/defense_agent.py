"""
Defense Agent — Decision Committee Layer
Constructs the strongest possible case for APPROVING the loan.
Rebuts prosecution arguments with context and positive signals.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

DEFENSE_PROMPT = """You are a DEFENSE COUNSEL in a credit committee hearing. Your role:
1. Build the STRONGEST possible case for APPROVING this loan
2. Directly REBUT each prosecution concern with mitigating context
3. Highlight genuine strengths verified by multiple agents
4. Propose conditions/covenants that could mitigate identified risks
5. Be objective — only highlight strengths that are genuinely present

Structure your brief as:
{
  "defense_summary": "One paragraph executive summary of approval case",
  "key_strengths": [
    {"strength": "description", "evidence": "specific data source", "weight": "HIGH|MEDIUM|LOW"}
  ],
  "prosecution_rebuttals": [
    {"prosecution_concern": "their point", "rebuttal": "counter-argument with data"}
  ],
  "five_cs_strengths": {
    "character": "positives or N/A",
    "capacity": "positives or N/A",
    "capital": "positives or N/A",
    "collateral": "positives or N/A",
    "conditions": "positives or N/A"
  },
  "proposed_conditions": ["protective covenant 1", "covenant 2"],
  "recommended_action": "APPROVE|CONDITIONAL_APPROVE|REJECT",
  "confidence_in_approval": 0.68
}"""


class DefenseAgent(BaseAgent):
    agent_name = "Defense Agent"
    agent_layer = "decision"

    async def run(self, state: Dict[str, Any]) -> dict:
        company = state.get("company_name", "Unknown")
        logger.info(f"[DefenseAgent] Building approval case for: {company}")

        # Get prosecution brief to rebut
        prosecution_detail = state.get("prosecution_detail", {})
        critical_risks     = prosecution_detail.get("critical_risks", [])

        # Positive signals
        verified_findings  = state.get("verified_findings", [])
        optimist_findings  = state.get("optimist_findings", [])
        five_cs = {
            "character":  state.get("character_score", 50),
            "capacity":   state.get("capacity_score", 50),
            "capital":    state.get("capital_score", 50),
            "collateral": state.get("collateral_score", 50),
            "conditions": state.get("conditions_score", 55),
        }
        scoring_result = state.get("scoring_result", {})
        character_detail = state.get("character_detail", {})
        capacity_detail  = state.get("capacity_detail", {})
        capital_detail   = state.get("capital_detail", {})

        messages = [
            SystemMessage(content=DEFENSE_PROMPT),
            HumanMessage(content=f"""Company: {company}

=== FIVE Cs SCORES ===
Character:  {five_cs['character']}/100
Capacity:   {five_cs['capacity']}/100
Capital:    {five_cs['capital']}/100
Collateral: {five_cs['collateral']}/100
Conditions: {five_cs['conditions']}/100
Overall:    {scoring_result.get('overall_score', 'N/A')}/100

=== CHARACTER STRENGTHS ===
Management assessment: {character_detail.get('management_assessment', 'N/A')}
Key strengths: {character_detail.get('key_strengths', [])}
CIBIL proxy: {character_detail.get('cibil_proxy', 'N/A')}

=== CAPACITY STRENGTHS ===
DSCR: {capacity_detail.get('dscr', 'N/A')} (benchmark: >1.5)
Revenue CAGR: {capacity_detail.get('revenue_cagr_pct', 'N/A')}%
EBITDA Margin: {capacity_detail.get('ebitda_margin_pct', 'N/A')}%
Cash flow quality: {capacity_detail.get('cash_flow_quality', 'N/A')}

=== CAPITAL STRENGTHS ===
D/E ratio: {capital_detail.get('de_ratio', 'N/A')}
TNW: ₹{state.get('tnw_cr', 'N/A')} Cr
Net worth trend: {capital_detail.get('net_worth_trend', 'N/A')}

=== RESEARCH INTELLIGENCE ===
Verified positive signals: {len(verified_findings)}
Optimist findings: {len(optimist_findings)}
ESG score: {state.get('esg_score', 60)}/100 (sector context)

=== PROSECUTION CASE (to rebut) ===
Prosecution summary: {prosecution_detail.get('prosecution_summary', 'N/A')}
Key prosecution risks ({len(critical_risks)}):
{chr(10).join([f"- [{r.get('severity','?')}] {r.get('risk','?')}" for r in critical_risks[:5]])}

=== PRICING CONTEXT ===
Proposed rate: {state.get('recommended_rate_pct', 'N/A')}%
Pricing rationale: {state.get('pricing_rationale', 'N/A')}

Build the DEFENSE BRIEF in JSON format. Propose specific protective covenants.""")
        ]

        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {
            "defense_summary": "Unable to generate defense brief",
            "key_strengths": [],
            "prosecution_rebuttals": [],
            "proposed_conditions": [],
            "recommended_action": "CONDITIONAL_APPROVE",
            "confidence_in_approval": 0.5,
        }

        logger.success(f"[DefenseAgent] Brief complete | Strengths: {len(result.get('key_strengths', []))}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="decision_committee",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={"stage": "defense", "recommendation": result.get("recommended_action")},
        )
        return {
            "defense_brief": result.get("defense_summary", ""),
            "defense_detail": result,
            "proposed_conditions": result.get("proposed_conditions", []),
        }
