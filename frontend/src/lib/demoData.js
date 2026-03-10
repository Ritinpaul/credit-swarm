/**
 * demoData.js — Pre-baked demo scenario data for offline frontend demo.
 * Ported from backend/demo/scenarios.py + scoring logic.
 * Allows full pipeline demo without running the backend.
 *
 * Pipeline: 18 AI agents + Ingestor + CAM Generator = 20 nodes total
 *   Ingestor (meta)
 *   → Character → Capacity → Capital → Collateral → Conditions  (5 Five Cs)
 *   → Optimist → Pessimist → Fact-Checker                       (3 Research)
 *   → ESG → AML/KYC → Forensic → Sector Stress → Entity Graph
 *     → Primary Insight                                          (6 Specialist)
 *   → ML Scoring → Prosecutor → Defense → Judge                 (4 Decision)
 *   → Constitutional Auditor                                     (Meta)
 *   → CAM Generator (meta)
 */

export const DEMO_SCENARIOS = {
    A: {
        id: "scenario_a",
        key: "A",
        name: "Titan Composites Ltd",
        subtitle: "Strong A-Grade Corporate — APPROVE",
        description: "Strong A-grade corporate with clean history and solid financials. Auto-approve path.",
        color: "green",
        sector: "Manufacturing",
        five_cs_scores: {
            character: 85,
            capacity: 82,
            capital: 75,
            collateral: 80,
            conditions: 78,
        },
        financials: {
            dscr: 2.4,
            icr: 5.2,
            de_ratio: 1.1,
            tnw_cr: 120.0,
            ltv_pct: 55.0,
            revenue: 450.0,
            revenue_cagr: 15.0,
            ebitda_margin_pct: 18.0,
        },
        overall_score: 81,
        credit_grade: "A",
        probability_of_default: 0.018,
        scoring_method: "xgboost_ensemble",
        verdict: "APPROVE",
        recommended_loan_amount_cr: 45.0,
        recommended_interest_rate_pct: 9.25,
        judge_rationale: "Strong financials with grade A. DSCR=2.40x, D/E=1.1x. Clean audit history, no AML flags, robust EBITDA margins. Recommended for immediate approval.",
        bias_detected: false,
        bias_report: "Constitutional audit passed — no discriminatory bias detected.",
        esg_score: 78,
        aml_critical_count: 0,
        forensic_critical_count: 0,
        benfords_result: { result: "NORMAL", deviation: 0.01 },
        stress_test_result: {
            base_pd: 0.018,
            base_grade: "A",
            p50_pd: 0.025,
            p95_pd: 0.065,
            worst_case_pd: 0.12,
            worst_case_grade: "BBB",
            prob_downgrade_pct: 8.2,
            simulations: 1000,
        },
        whatif_results: [
            { name: "Revenue -20%", score_delta: -8, new_pd: 0.035, new_grade: "A-", recommended_action: "Monitor" },
            { name: "DSCR drops to 1.2x", score_delta: -12, new_pd: 0.055, new_grade: "BBB+", recommended_action: "Review covenants" },
            { name: "Sector downturn", score_delta: -6, new_pd: 0.028, new_grade: "A-", recommended_action: "No action" },
            { name: "Interest rate +200bps", score_delta: -5, new_pd: 0.024, new_grade: "A", recommended_action: "No action" },
        ],
    },
    B: {
        id: "scenario_b",
        key: "B",
        name: "Shree Textiles Pvt Ltd",
        subtitle: "High-Risk Profile — REJECT",
        description: "High-risk profile with circular trading flags, AML alerts, and poor DSCR. Auto-reject path.",
        color: "red",
        sector: "Textiles",
        five_cs_scores: {
            character: 35,
            capacity: 40,
            capital: 30,
            collateral: 45,
            conditions: 40,
        },
        financials: {
            dscr: 0.8,
            icr: 1.1,
            de_ratio: 4.5,
            tnw_cr: -5.0,
            ltv_pct: 95.0,
            revenue: 85.0,
            revenue_cagr: -5.0,
            ebitda_margin_pct: 4.0,
        },
        overall_score: 38,
        credit_grade: "CCC",
        probability_of_default: 0.22,
        scoring_method: "xgboost_ensemble",
        verdict: "REJECT",
        recommended_loan_amount_cr: null,
        recommended_interest_rate_pct: null,
        judge_rationale: "High-risk profile (grade CCC, PD=22.00%). Multiple AML red flags, circular trading patterns with Shree Trading Ltd, negative tangible net worth, and DSCR below 1.0x make credit unviable.",
        bias_detected: false,
        bias_report: "Constitutional audit passed — no discriminatory bias detected in demo scenario.",
        esg_score: 40,
        aml_critical_count: 2,
        forensic_critical_count: 3,
        benfords_result: { result: "SUSPICIOUS", deviation: 0.12 },
        phoenix_companies: [{ name: "Shree Trading Ltd", overlap: 3 }],
        stress_test_result: {
            base_pd: 0.22,
            base_grade: "CCC",
            p50_pd: 0.35,
            p95_pd: 0.68,
            worst_case_pd: 0.85,
            worst_case_grade: "D",
            prob_downgrade_pct: 72.5,
            simulations: 1000,
        },
        whatif_results: [
            { name: "Revenue -20%", score_delta: -15, new_pd: 0.45, new_grade: "CC", recommended_action: "Immediate exit" },
            { name: "AML cleared", score_delta: +12, new_pd: 0.14, new_grade: "B-", recommended_action: "Re-evaluate" },
            { name: "Collateral +50%", score_delta: +8, new_pd: 0.17, new_grade: "B-", recommended_action: "Still reject" },
            { name: "New promoter equity", score_delta: +10, new_pd: 0.15, new_grade: "B", recommended_action: "Conditional review" },
        ],
    },
    C: {
        id: "scenario_c",
        key: "C",
        name: "Metro Agri Export Ltd",
        subtitle: "Moderate Leverage — CONDITIONAL",
        description: "Moderate leverage but strong promoter record. Conditional approval path with strict covenants.",
        color: "amber",
        sector: "Agriculture",
        five_cs_scores: {
            character: 75,
            capacity: 65,
            capital: 60,
            collateral: 70,
            conditions: 68,
        },
        financials: {
            dscr: 1.45,
            icr: 2.8,
            de_ratio: 2.8,
            tnw_cr: 45.0,
            ltv_pct: 68.0,
            revenue: 120.0,
            revenue_cagr: 8.0,
            ebitda_margin_pct: 11.0,
        },
        overall_score: 65,
        credit_grade: "BBB",
        probability_of_default: 0.065,
        scoring_method: "xgboost_ensemble",
        verdict: "CONDITIONAL_APPROVE",
        recommended_loan_amount_cr: 18.0,
        recommended_interest_rate_pct: 11.75,
        judge_rationale: "Moderate profile with grade BBB. Approval subject to additional collateral and quarterly monitoring covenants. Strong promoter track record partially offsets leverage concerns.",
        bias_detected: false,
        bias_report: "Constitutional audit passed — no discriminatory bias detected in demo scenario.",
        esg_score: 65,
        aml_critical_count: 0,
        forensic_critical_count: 0,
        benfords_result: { result: "NORMAL", deviation: 0.03 },
        stress_test_result: {
            base_pd: 0.065,
            base_grade: "BBB",
            p50_pd: 0.085,
            p95_pd: 0.18,
            worst_case_pd: 0.32,
            worst_case_grade: "B-",
            prob_downgrade_pct: 28.4,
            simulations: 1000,
        },
        whatif_results: [
            { name: "Revenue -20%", score_delta: -10, new_pd: 0.11, new_grade: "BB+", recommended_action: "Tighten covenants" },
            { name: "Monsoon failure", score_delta: -14, new_pd: 0.15, new_grade: "BB-", recommended_action: "Insurance mandate" },
            { name: "Export ban lifted", score_delta: +8, new_pd: 0.04, new_grade: "A-", recommended_action: "Upgrade outlook" },
            { name: "D/E drops to 2.0x", score_delta: +6, new_pd: 0.045, new_grade: "BBB+", recommended_action: "Improve terms" },
        ],
    },
}

/**
 * Simulated agent timeline events for demo.
 * 18 AI agents sequenced in the exact pipeline order from orchestrator.py.
 */
export function generateDemoTimeline(scenario) {
    const agents = [
        // ── Phase 3.1: Five Cs (5 agents) ─────────────────────────────────
        { agent_name: "Character Agent", agent_layer: "Five Cs Analysis", event_type: "agent_done", data: { finding: `Character assessment complete. Promoter track record score: ${scenario.five_cs_scores.character}/100.` } },
        { agent_name: "Capacity Agent", agent_layer: "Five Cs Analysis", event_type: "agent_done", data: { finding: `Cash flow analysis complete. DSCR: ${scenario.financials.dscr}x, ICR: ${scenario.financials.icr}x. Score: ${scenario.five_cs_scores.capacity}/100.` } },
        { agent_name: "Capital Agent", agent_layer: "Five Cs Analysis", event_type: "agent_done", data: { finding: `Capital structure assessed. D/E Ratio: ${scenario.financials.de_ratio}x, TNW: ₹${scenario.financials.tnw_cr} Cr. Score: ${scenario.five_cs_scores.capital}/100.` } },
        { agent_name: "Collateral Agent", agent_layer: "Five Cs Analysis", event_type: "agent_done", data: { finding: `Collateral valuation done. LTV: ${scenario.financials.ltv_pct}%. Score: ${scenario.five_cs_scores.collateral}/100.` } },
        { agent_name: "Conditions Agent", agent_layer: "Five Cs Analysis", event_type: "agent_done", data: { finding: `Macroeconomic conditions assessed for ${scenario.sector} sector. Score: ${scenario.five_cs_scores.conditions}/100.` } },

        // ── Phase 2.1: Research Swarm (3 agents) ──────────────────────────
        { agent_name: "Optimist Agent", agent_layer: "Research Swarm", event_type: "agent_done", data: { finding: `Identified ${scenario.overall_score >= 60 ? 'strong growth trajectory' : 'limited upside'} in ${scenario.sector} sector. Revenue CAGR: ${scenario.financials.revenue_cagr}%.` } },
        { agent_name: "Pessimist Agent", agent_layer: "Research Swarm", event_type: "agent_done", data: { finding: scenario.overall_score >= 60 ? `Moderate leverage concerns flagged. D/E at ${scenario.financials.de_ratio}x needs monitoring.` : `Critical red flags: DSCR below 1.0x, negative net worth, multiple AML alerts.` } },
        { agent_name: "Fact-Checker Agent", agent_layer: "Research Swarm", event_type: "agent_done", data: { finding: `Cross-verified financial data. Benford's Law analysis: ${scenario.benfords_result.result} (deviation: ${scenario.benfords_result.deviation}).` } },

        // ── Phase 2.3: Specialist Intelligence (6 agents) ─────────────────
        { agent_name: "ESG Risk Agent", agent_layer: "Specialist Intelligence", event_type: "agent_done", data: { finding: `ESG compliance score: ${scenario.esg_score}/100. ${scenario.esg_score >= 70 ? 'No material ESG risks identified.' : 'Environmental and governance concerns noted.'}` } },
        { agent_name: "AML/KYC Agent", agent_layer: "Specialist Intelligence", event_type: "agent_done", data: { finding: `AML screening ${scenario.aml_critical_count === 0 ? 'clear — no sanctions or PEP matches' : `flagged ${scenario.aml_critical_count} critical alerts. Mandatory review required.`}` } },
        { agent_name: "Forensic Accounting", agent_layer: "Specialist Intelligence", event_type: "agent_done", data: { finding: `Forensic analysis ${scenario.forensic_critical_count === 0 ? 'passed — no anomalies in reported financials' : `detected ${scenario.forensic_critical_count} critical issues. ${scenario.phoenix_companies?.length ? 'Phoenix company pattern detected: ' + scenario.phoenix_companies[0].name : ''}`}` } },
        { agent_name: "Sector Stress Agent", agent_layer: "Specialist Intelligence", event_type: "agent_done", data: { finding: `${scenario.sector} sector outlook: ${scenario.overall_score >= 60 ? 'Stable with moderate growth prospects' : 'Under stress — demand contraction expected'}.` } },
        { agent_name: "Entity Graph Builder", agent_layer: "Specialist Intelligence", event_type: "agent_done", data: { finding: `Knowledge graph constructed. ${scenario.phoenix_companies?.length ? `Phoenix company detected: ${scenario.phoenix_companies[0].name} with ${scenario.phoenix_companies[0].overlap} director overlaps.` : 'No circular ownership or phoenix company patterns detected.'}` } },
        { agent_name: "Primary Insight Portal", agent_layer: "Specialist Intelligence", event_type: "agent_done", data: { finding: `Aggregated insights from all specialist agents. Score adjustment: ${scenario.overall_score >= 60 ? '+2 (positive outlook)' : '-5 (risk premium)'}.` } },

        // ── Phase 3.2: Decision Committee (4 agents) ──────────────────────
        { agent_name: "ML Scoring Engine", agent_layer: "Decision Committee", event_type: "score_update", data: { finding: `XGBoost+LightGBM ensemble computed. Overall Score: ${scenario.overall_score}/100, Grade: ${scenario.credit_grade}, PD: ${(scenario.probability_of_default * 100).toFixed(1)}%.`, overall_score: scenario.overall_score, credit_grade: scenario.credit_grade } },
        { agent_name: "Prosecutor Agent", agent_layer: "Decision Committee", event_type: "agent_done", data: { finding: scenario.verdict === "APPROVE" ? "Limited grounds for rejection. Key metrics exceed thresholds." : scenario.verdict === "REJECT" ? "Strong grounds for rejection: multiple compliance failures, negative net worth, sub-par cash coverage." : "Moderate concerns: leverage approaching limits, sector-specific risks warrant conditions." } },
        { agent_name: "Defense Agent", agent_layer: "Decision Committee", event_type: "agent_done", data: { finding: scenario.verdict === "APPROVE" ? "Strong case for approval: proven promoter, excellent DSCR coverage, diversified revenue." : scenario.verdict === "REJECT" ? "Unable to mount effective defense — fundamental credit metrics are breached." : "Promoter track record and growing revenue partially offset leverage concerns." } },
        { agent_name: "Judge Agent", agent_layer: "Decision Committee", event_type: "verdict_rendered", data: { finding: `Final verdict: ${scenario.verdict}. ${scenario.judge_rationale}`, verdict: scenario.verdict } },
    ]

    return agents
}

export function getDemoScenarioList() {
    return Object.entries(DEMO_SCENARIOS).map(([key, s]) => ({
        id: s.id,
        key,
        name: s.name,
        subtitle: s.subtitle,
        description: s.description,
        color: s.color,
        verdict: s.verdict,
        score: s.overall_score,
        grade: s.credit_grade,
    }))
}
