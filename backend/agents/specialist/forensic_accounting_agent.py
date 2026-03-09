"""
Agent 11: Forensic Accounting Agent
Applies financial forensics to detect earnings manipulation:
- Benford's Law (first-digit distribution test)
- Beneish M-Score (8-variable earnings manipulation model)
- Altman Z-Score (bankruptcy prediction)
- Cash flow vs Net Income divergence
- Revenue recognition anomalies
"""
import math
from collections import Counter
from typing import Any, Dict, List, Optional
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage
import re

from backend.agents.base_agent import BaseAgent


FORENSIC_SYSTEM_PROMPT = """You are a forensic accountant and chartered accountant with expertise in fraud detection.
Your role is to analyze financial statements for earnings manipulation, creative accounting, and fraud signals.

Analyze for:
1. BENFORD'S LAW: Distribution of leading digits in financial numbers (should follow log distribution)
2. BENEISH M-SCORE: 8-variable model - DSRI, GMI, AQI, SGI, DEPI, SGAI, LVGI, TATA
3. ALTMAN Z-SCORE: Working capital, retained earnings, EBIT, market cap, sales (all scaled by total assets)
4. CASH FLOW ANOMALIES: Large divergence between reported profit and operating cash flow
5. REVENUE RECOGNITION: Channel stuffing, bill-and-hold, side letters
6. AUDITOR RED FLAGS: Qualified opinions, emphasis of matter, going concern, auditor changes

For each forensic finding output:
{
  "test_name": "Benford's Law|M-Score|Z-Score|Cash Flow|Revenue|Auditor",
  "finding": "Specific finding",
  "numerical_result": "e.g. M-Score: -1.78 (manipulation likely if > -1.78)",
  "interpretation": "What this means for creditworthiness",
  "severity": "CRITICAL|HIGH|MEDIUM|LOW|CLEAN",
  "source_evidence": "Which line items or ratios drove this result",
  "confidence": 0.9
}
Output a JSON array of findings."""


class ForensicAccountingAgent(BaseAgent):
    agent_name = "Forensic Accounting Agent"
    agent_layer = "specialist"

    def run_benfords_law(self, numbers: List[float]) -> Dict:
        """Tests if a list of financial numbers follows Benford's Law."""
        if len(numbers) < 10:
            return {"result": "insufficient_data", "deviation": None}

        first_digits = [int(str(abs(n)).replace(".", "")[0]) for n in numbers if n != 0]
        if not first_digits:
            return {"result": "insufficient_data", "deviation": None}

        observed = Counter(first_digits)
        benfords = {d: math.log10(1 + 1/d) for d in range(1, 10)}

        total = len(first_digits)
        deviation = sum(
            abs(observed.get(d, 0)/total - benfords[d])
            for d in range(1, 10)
        ) / 9

        return {
            "result": "SUSPICIOUS" if deviation > 0.10 else "NORMAL",
            "deviation": round(deviation, 4),
            "sample_size": total,
            "interpretation": (
                "High deviation from Benford's Law suggests possible data fabrication."
                if deviation > 0.10 else
                "Number distribution is consistent with Benford's Law (normal)."
            )
        }

    def extract_numbers_from_text(self, text: str) -> List[float]:
        """Extract all numerical values (in crores/lakhs context) from document text."""
        # Match numbers like 1,234.56 or 12345 or 1,23,456.78
        pattern = r'\b(\d{1,3}(?:,\d{2,3})*(?:\.\d+)?)\b'
        raw = re.findall(pattern, text)
        numbers = []
        for r in raw:
            try:
                numbers.append(float(r.replace(",", "")))
            except ValueError:
                continue
        return [n for n in numbers if n > 100]  # Only financially significant numbers

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name = state.get("company_name", "Unknown")
        doc_text = state.get("parsed_documents_text", "")

        logger.info(f"[ForensicAccountingAgent] Running forensic analysis on: {company_name}")

        # Run Benford's Law on extracted numbers
        numbers = self.extract_numbers_from_text(doc_text)
        benfords_result = self.run_benfords_law(numbers)
        logger.info(f"[ForensicAccountingAgent] Benford's: {benfords_result['result']} | deviation={benfords_result.get('deviation')}")

        messages = [
            SystemMessage(content=FORENSIC_SYSTEM_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

PRE-COMPUTED FORENSIC TEST:
Benford's Law Test (on {benfords_result.get('sample_size', 0)} financial numbers extracted from documents):
- Result: {benfords_result['result']}
- Deviation from expected: {benfords_result.get('deviation', 'N/A')}
- Interpretation: {benfords_result.get('interpretation', '')}

Now perform the remaining forensic tests using the financial data below.
Annual Report / Financial Statements:
{doc_text[:7000]}

For M-Score and Z-Score, extract all available line items (Revenue, COGS, Receivables, 
Total Assets, Current Assets, Current Liabilities, Net Income, EBIT, Operating Cash Flow).
Compute what you can; flag missing data clearly.

Output ALL forensic findings as a JSON array.
""")
        ]

        response = await self.llm.ainvoke(messages)
        findings = self._safe_parse_json(response.content)

        # Inject the Benford's result as a finding if not already included
        has_benfords = any("benford" in f.get("test_name", "").lower() for f in findings)
        if not has_benfords:
            findings.insert(0, {
                "test_name": "Benford's Law",
                "finding": benfords_result["result"],
                "numerical_result": f"Deviation = {benfords_result.get('deviation', 'N/A')}",
                "interpretation": benfords_result.get("interpretation", ""),
                "severity": "HIGH" if benfords_result["result"] == "SUSPICIOUS" else "CLEAN",
                "source_evidence": f"Analysed {benfords_result.get('sample_size', 0)} financial figures",
                "confidence": 0.85,
            })

        critical_count = sum(1 for f in findings if f.get("severity") in ("CRITICAL", "HIGH"))
        logger.success(f"[ForensicAccountingAgent] {len(findings)} forensic findings | {critical_count} critical/high")

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="agent_finding",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={
                "forensic_findings": findings,
                "benfords_result": benfords_result,
                "critical_count": critical_count,
            },
        )

        return {
            "forensic_findings": findings,
            "benfords_result": benfords_result,
            "forensic_critical_count": critical_count,
            "forensic_done": True,
        }
