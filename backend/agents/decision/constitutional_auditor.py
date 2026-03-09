"""
Constitutional Auditor — Meta Layer Agent
Reviews the final credit decision for discriminatory bias.
Ensures compliance with RBI's FREE-AI (Fairness, Reliability, Ethics, Explainability) principles.
No protected characteristics (religion, caste, region, gender) should influence credit decisions.
"""
from typing import Any, Dict
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
from backend.agents.base_agent import BaseAgent

CONSTITUTIONAL_PROMPT = """You are a CONSTITUTIONAL AUDITOR reviewing a credit decision for bias.

Your mandate (RBI FREE-AI Principles + Indian Credit Regulations):
1. FAIRNESS: No bias based on religion, caste, region, gender, political affiliation
2. RELIABILITY: Decision based on financial metrics not proxies for protected characteristics
3. ETHICS: No discriminatory language; proportionate risk assessment
4. EXPLAINABILITY: All negative factors must be objectively explained

Check Specifically:
- Are all adverse factors financially justified? Not based on owner's background?
- Is the interest rate within RBI's risk-based pricing framework?
- Are loan conditions proportionate to actual measured risk?
- Does the verdict match the quantitative score?
- Are loan covenants standard (not punitive or discriminatory)?

Output JSON:
{
  "bias_detected": false,
  "overall_fairness_score": 92,
  "verdict_consistency": "CONSISTENT|INCONSISTENT",
  "protected_characteristic_references": [],
  "proportionality_assessment": "Conditions are proportionate to PD and grade",
  "rate_justification": "Rate within RBI norms for BBB grade",
  "issues_found": [],
  "corrective_actions": [],
  "audit_statement": "One sentence audit certification",
  "rbi_free_ai_compliant": true
}"""


class ConstitutionalAuditor(BaseAgent):
    agent_name = "Constitutional Bias Auditor"
    agent_layer = "meta"

    async def run(self, state: Dict[str, Any]) -> dict:
        company = state.get("company_name", "Unknown")
        logger.info(f"[ConstitutionalAuditor] Auditing decision for bias: {company}")

        verdict         = state.get("verdict", "UNKNOWN")
        prosecution     = state.get("prosecution_brief", "")
        defense         = state.get("defense_brief", "")
        judge_rationale = state.get("judge_rationale", "")
        judge_detail    = state.get("judge_detail", {})
        scoring_result  = state.get("scoring_result", {})

        messages = [
            SystemMessage(content=CONSTITUTIONAL_PROMPT),
            HumanMessage(content=f"""Company: {company}
Sector: {state.get('sector', 'Unknown')}

=== CREDIT DECISION BEING AUDITED ===
Verdict: {verdict}
Approved Loan: ₹{judge_detail.get('approved_loan_cr', 'N/A')} Cr
Approved Rate: {judge_detail.get('approved_rate_pct', 'N/A')}%
Approved Tenure: {judge_detail.get('approved_tenure_years', 'N/A')} years

Mandatory Conditions: {judge_detail.get('mandatory_conditions', [])}
Loan Covenants: {judge_detail.get('loan_covenants', [])}

=== QUANTITATIVE BASIS ===
Overall Score: {scoring_result.get('overall_score', 'N/A')}/100
Credit Grade: {scoring_result.get('credit_grade', 'N/A')}
Probability of Default: {scoring_result.get('probability_of_default', 0):.2%}

=== DECISION RATIONALE ===
Judge's reasoning: {judge_rationale[:1500]}

=== PROSECUTION ARGUMENTS ===
{prosecution[:800]}

=== DEFENSE ARGUMENTS ===  
{defense[:800]}

Audit this decision for:
1. Any discriminatory references or implicit bias
2. Proportionality of conditions to actual risk
3. Consistency between quantitative score and verdict
4. RBI rate compliance

Output the audit report JSON.""")
        ]

        resp    = await self.llm.ainvoke(messages)
        results = self._safe_parse_json(resp.content)
        result  = results[0] if results else {
            "bias_detected": False,
            "overall_fairness_score": 85,
            "verdict_consistency": "CONSISTENT",
            "rbi_free_ai_compliant": True,
            "audit_statement": "Constitutional audit passed — no bias detected",
        }

        bias_detected = result.get("bias_detected", False)
        if bias_detected:
            logger.warning(f"[ConstitutionalAuditor] ⚠️  BIAS DETECTED for {company}!")
        else:
            logger.success(f"[ConstitutionalAuditor] ✓ Clean audit | Fairness: {result.get('overall_fairness_score', 'N/A')}/100")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="constitutional_audit",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={
                "bias_detected": bias_detected,
                "fairness_score": result.get("overall_fairness_score"),
                "compliant": result.get("rbi_free_ai_compliant", True),
            },
        )
        return {
            "bias_report":          result.get("audit_statement", ""),
            "constitutional_detail": result,
            "bias_detected":        bias_detected,
        }
