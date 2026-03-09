"""
Judge Agent — Decision Committee Layer
Impartial arbiter who weighs prosecution vs defense briefs.
Produces the FINAL VERDICT with loan amount, rate, and conditions.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

JUDGE_PROMPT = """You are an IMPARTIAL JUDGE in a credit committee. You have heard:
1. The prosecution case (reasons to reject)
2. The defense case (reasons to approve)
3. The ML model's quantitative risk assessment

Your task: Render a FAIR, EVIDENCE-BASED verdict following RBI credit appraisal norms.

Valid verdicts:
- APPROVE: Strong creditworthiness, approve at recommended rate
- CONDITIONAL_APPROVE: Approve with specific conditions/covenants required
- REJECT: Risks outweigh benefits, reject loan
- ESCALATE_SENIOR: Case requires senior credit officer review (borderline)

Output JSON:
{
  "verdict": "APPROVE|CONDITIONAL_APPROVE|REJECT|ESCALATE_SENIOR",
  "confidence": 0.82,
  "rationale": "2-3 paragraph judicial reasoning citing specific evidence",
  "approved_loan_cr": 15.0,
  "approved_rate_pct": 11.5,
  "approved_tenure_years": 5,
  "mandatory_conditions": [
    "Quarterly financial monitoring",
    "Personal guarantee of promoters"
  ],
  "monitoring_triggers": [
    "If DSCR drops below 1.2x, initiate enhanced monitoring"
  ],
  "loan_covenants": [
    "Maintain D/E ratio below 3.0x",
    "No new external borrowings without bank NOC"
  ],
  "dissenting_note": null,
  "verdict_summary": "One sentence verdict for the CAM document"
}"""


class JudgeAgent(BaseAgent):
    agent_name = "Judge Agent"
    agent_layer = "decision"

    async def run(self, state: Dict[str, Any]) -> dict:
        company = state.get("company_name", "Unknown")
        logger.info(f"[JudgeAgent] Rendering verdict for: {company}")

        scoring_result     = state.get("scoring_result", {})
        prosecution_detail = state.get("prosecution_detail", {})
        defense_detail     = state.get("defense_detail", {})
        proposed_conditions = state.get("proposed_conditions", [])
        risk_premium_result = state.get("risk_premium_result", {})

        messages = [
            SystemMessage(content=JUDGE_PROMPT),
            HumanMessage(content=f"""Company: {company}

=== QUANTITATIVE ASSESSMENT (ML Model) ===
Overall Score:           {scoring_result.get('overall_score', 'N/A')}/100
Credit Grade:            {scoring_result.get('credit_grade', 'N/A')}
Probability of Default:  {scoring_result.get('probability_of_default', 'N/A'):.2%}
Recommended Rate:        {risk_premium_result.get('recommended_rate_pct', 'N/A')}%
Max Recommended Loan:    ₹{risk_premium_result.get('max_loan_cr', 'N/A')} Crore
Max Tenure:              {risk_premium_result.get('max_tenure_years', 'N/A')} years

Five Cs Breakdown:
{scoring_result.get('five_cs_breakdown', {})}

Score Adjustments:
{scoring_result.get('adjustment_breakdown', [])}

=== PROSECUTION BRIEF ===
{state.get('prosecution_brief', 'No prosecution brief available')}

Prosecution recommended action: {prosecution_detail.get('recommended_action', 'N/A')}
Prosecution confidence: {prosecution_detail.get('confidence_in_rejection', 'N/A')}

=== DEFENSE BRIEF ===
{state.get('defense_brief', 'No defense brief available')}

Defense recommended action: {defense_detail.get('recommended_action', 'N/A')}
Defense confidence: {defense_detail.get('confidence_in_approval', 'N/A')}

Proposed covenants from defense: {proposed_conditions[:5]}

=== ADDITIONAL CONTEXT ===
AML Mandatory Review: {state.get('aml_mandatory_review', False)}
Phoenix Companies: {len(state.get('phoenix_companies', []))}
Benfords Law: {state.get('benfords_result', {}).get('result', 'N/A')}
Hallucinations caught: {state.get('hallucination_count', 0)}
Credit Officer Adjustment: {state.get('primary_insight_adjustment', 0)} points

Render your JUDICIAL VERDICT in JSON format. Be fair, cite evidence, be specific about loan terms.""")
        ]

        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {
            "verdict": "ESCALATE_SENIOR",
            "confidence": 0.50,
            "rationale": "Insufficient data to render clear verdict",
            "verdict_summary": "Escalate to senior credit officer for review",
        }

        verdict = result.get("verdict", "ESCALATE_SENIOR")
        logger.success(f"[JudgeAgent] Verdict: {verdict} | Confidence: {result.get('confidence', 0):.0%}")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="verdict",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={
                "verdict": verdict,
                "approved_loan_cr": result.get("approved_loan_cr"),
                "approved_rate_pct": result.get("approved_rate_pct"),
                "confidence": result.get("confidence"),
            },
        )
        return {
            "verdict":             verdict,
            "judge_rationale":     result.get("rationale", ""),
            "recommended_loan_cr": result.get("approved_loan_cr"),
            "recommended_rate_pct": result.get("approved_rate_pct"),
            "judge_detail":        result,
            "loan_covenants":      result.get("loan_covenants", []),
            "mandatory_conditions": result.get("mandatory_conditions", []),
        }
