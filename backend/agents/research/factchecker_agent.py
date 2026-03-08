"""
Fact-Checker Agent — validates claims from Optimist and Pessimist, eliminates hallucinations.
This is the most critical agent for hackathon credibility.
"""
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent


FACTCHECKER_SYSTEM_PROMPT = """You are a rigorous fact-checking agent for a credit risk system.
You receive findings from both an Optimist analyst and a Pessimist analyst.
Your job is to:
1. Verify each claim — can it be confirmed from the provided documents or known data?
2. Flag hallucinations — claims not backed by any evidence
3. Reconcile conflicting claims — who is right when Optimist and Pessimist disagree?
4. Output a final VERIFIED list of facts with confidence scores

For each finding, output:
{
  "claim": "The original claim",
  "source_agent": "optimist|pessimist",
  "verdict": "VERIFIED|DISPUTED|UNVERIFIABLE|HALLUCINATION",
  "justification": "Why you reached this verdict",
  "adjusted_confidence": 0.85,
  "final_impact": "positive|negative|neutral"
}"""


class FactCheckerAgent(BaseAgent):
    agent_name = "Fact-Checker Agent"
    agent_layer = "research_swarm"

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name     = state.get("company_name", "Unknown Company")
        doc_text         = state.get("parsed_documents_text", "")
        optimist_claims  = state.get("optimist_findings", [])
        pessimist_claims = state.get("pessimist_findings", [])

        logger.info(f"[FactChecker] Validating {len(optimist_claims)} optimist + {len(pessimist_claims)} pessimist findings")

        # Serialize claims into readable format for the LLM
        opt_text = "\n".join([f"OPTIMIST: {c.get('title','?')} — {c.get('detail','')[:200]}" for c in optimist_claims])
        pes_text = "\n".join([f"PESSIMIST: {c.get('title','?')} — {c.get('detail','')[:200]}" for c in pessimist_claims])

        messages = [
            SystemMessage(content=FACTCHECKER_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

OPTIMIST CLAIMS:
{opt_text or "None"}

PESSIMIST CLAIMS:
{pes_text or "None"}

SOURCE DOCUMENTS (Ground Truth — use this to verify all claims):
{doc_text[:8000]}

Verify EVERY claim. Output a JSON array of verdicts.
""")
        ]

        response = await self.llm.ainvoke(messages)
        raw_content = response.content if hasattr(response, "content") else str(response)
        verdicts = self._safe_parse_json(raw_content)

        # Count verified, disputed, hallucinations
        verified_count     = sum(1 for v in verdicts if v.get("verdict") == "VERIFIED")
        hallucination_count = sum(1 for v in verdicts if v.get("verdict") == "HALLUCINATION")
        logger.success(f"[FactChecker] {verified_count} verified / {hallucination_count} hallucinations caught")

        # Stream the summary to the frontend
        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="agent_finding",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={
                "verdicts": verdicts,
                "verified_count": verified_count,
                "hallucinations_caught": hallucination_count,
            },
        )

        # Build a clean list of verified findings for downstream agents
        verified_findings = [v for v in verdicts if v.get("verdict") in ("VERIFIED", "DISPUTED")]

        return {
            "factchecked_findings": verdicts,
            "verified_findings": verified_findings,
            "hallucination_count": hallucination_count,
            "factchecker_done": True,
        }
