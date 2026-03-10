/**
 * generateCAMReport.js — Generates a downloadable Credit Appraisal Memorandum
 * as a styled HTML file from demo scenario data.
 */

export function downloadDemoCAM(scenario, agentEvents) {
    const verdictLabel = {
        APPROVE: 'APPROVED',
        REJECT: 'REJECTED',
        CONDITIONAL_APPROVE: 'CONDITIONAL APPROVAL',
        ESCALATE_SENIOR: 'ESCALATED',
    }

    const now = new Date().toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'long',
        year: 'numeric',
    })

    const s = scenario
    const fiveCs = s.five_cs_scores
    const fin = s.financials
    const vLabel = verdictLabel[s.verdict] || s.verdict
    const badgeClass = s.verdict === 'APPROVE' ? 'approve' : s.verdict === 'REJECT' ? 'reject' : 'conditional'

    // Build ratio rows
    const ratios = [
        { name: 'DSCR', val: fin.dscr + 'x', bench: '\u2265 1.25x', pass: fin.dscr >= 1.25 },
        { name: 'ICR', val: fin.icr + 'x', bench: '\u2265 2.0x', pass: fin.icr >= 2.0 },
        { name: 'D/E Ratio', val: fin.de_ratio + 'x', bench: '\u2264 3.0x', pass: fin.de_ratio <= 3.0 },
        { name: 'TNW', val: '\u20B9' + fin.tnw_cr + ' Cr', bench: '> 0', pass: fin.tnw_cr > 0 },
        { name: 'LTV', val: fin.ltv_pct + '%', bench: '\u2264 75%', pass: fin.ltv_pct <= 75 },
        { name: 'EBITDA Margin', val: fin.ebitda_margin_pct + '%', bench: '\u2265 10%', pass: fin.ebitda_margin_pct >= 10 },
    ]

    const ratioRows = ratios.map(r =>
        '<tr><td>' + r.name + '</td><td>' + r.val + '</td><td>' + r.bench + '</td><td class="' +
        (r.pass ? 'pass' : 'fail') + '">' + (r.pass ? '\u2713 PASS' : '\u2717 FAIL') + '</td></tr>'
    ).join('\n')

    // Build compliance rows
    const complianceRows = [
        '<tr><td>AML/KYC Screening</td><td class="' + (s.aml_critical_count === 0 ? 'pass' : 'fail') + '">' +
        (s.aml_critical_count === 0 ? '\u2713 CLEAR' : '\u2717 ' + s.aml_critical_count + ' ALERTS') +
        '</td><td>' + (s.aml_critical_count === 0 ? 'No sanctions or PEP matches found' : 'Critical alerts require mandatory review') + '</td></tr>',

        '<tr><td>Forensic Accounting</td><td class="' + (s.forensic_critical_count === 0 ? 'pass' : 'fail') + '">' +
        (s.forensic_critical_count === 0 ? '\u2713 CLEAN' : '\u2717 ' + s.forensic_critical_count + ' ISSUES') +
        '</td><td>' + (s.forensic_critical_count === 0 ? 'No anomalies detected' : 'Critical irregularities found') + '</td></tr>',

        '<tr><td>Benford\'s Law Test</td><td class="' + (s.benfords_result.result === 'NORMAL' ? 'pass' : 'fail') + '">' +
        (s.benfords_result.result === 'NORMAL' ? '\u2713 NORMAL' : '\u2717 SUSPICIOUS') +
        '</td><td>Deviation: ' + s.benfords_result.deviation + '</td></tr>',

        '<tr><td>ESG Compliance</td><td class="' + (s.esg_score >= 60 ? 'pass' : 'fail') + '">' +
        s.esg_score + '/100</td><td>' + (s.esg_score >= 70 ? 'No material ESG risks' : 'Environmental/governance concerns noted') + '</td></tr>',

        '<tr><td>Constitutional Bias Audit</td><td class="' + (!s.bias_detected ? 'pass' : 'fail') + '">' +
        (!s.bias_detected ? '\u2713 PASSED' : '\u2717 BIAS FOUND') + '</td><td>' + s.bias_report + '</td></tr>',
    ].join('\n')

    // Build stress test rows
    const stressRows = [
        '<tr><td>Base PD</td><td>' + (s.stress_test_result.base_pd * 100).toFixed(2) + '%</td></tr>',
        '<tr><td>Base Grade</td><td>' + s.stress_test_result.base_grade + '</td></tr>',
        '<tr><td>P50 Median PD</td><td>' + (s.stress_test_result.p50_pd * 100).toFixed(2) + '%</td></tr>',
        '<tr><td>P95 Severe PD</td><td>' + (s.stress_test_result.p95_pd * 100).toFixed(2) + '%</td></tr>',
        '<tr><td>Worst Observed PD</td><td>' + (s.stress_test_result.worst_case_pd * 100).toFixed(2) + '%</td></tr>',
        '<tr><td>Worst Case Grade</td><td>' + s.stress_test_result.worst_case_grade + '</td></tr>',
        '<tr><td>Downgrade Probability</td><td>' + s.stress_test_result.prob_downgrade_pct + '%</td></tr>',
        '<tr><td>Monte Carlo Simulations</td><td>' + s.stress_test_result.simulations.toLocaleString() + '</td></tr>',
    ].join('\n')

    // Build what-if rows
    const whatifRows = s.whatif_results.map(w =>
        '<tr><td>' + w.name + '</td><td>' + (w.score_delta > 0 ? '+' : '') + w.score_delta +
        '</td><td>' + (w.new_pd * 100).toFixed(2) + '%</td><td>' + w.new_grade +
        '</td><td>' + w.recommended_action + '</td></tr>'
    ).join('\n')

    // Build agent rows — filter out any undefined entries
    const safeEvents = (agentEvents || []).filter(function (e) { return e && e.agent_name })
    const agentRows = safeEvents.map(function (e) {
        return '<div class="agent-row"><div class="agent-name">' + e.agent_name +
            '</div><span class="agent-layer">' + (e.agent_layer || '') +
            '</span><br/>' + (e.data && e.data.finding ? e.data.finding : '\u2014') + '</div>'
    }).join('\n')

    // Loan row
    const loanRow = s.recommended_loan_amount_cr
        ? '<tr><th>Recommended Loan</th><td>\u20B9' + s.recommended_loan_amount_cr + ' Cr</td><th>Interest Rate</th><td>' + s.recommended_interest_rate_pct + '%</td></tr>'
        : ''

    const htmlParts = [
        '<!DOCTYPE html>',
        '<html><head><meta charset="utf-8"><title>CAM \u2014 ' + s.name + '</title>',
        '<style>',
        '*{margin:0;padding:0;box-sizing:border-box}',
        "body{font-family:'Segoe UI',system-ui,sans-serif;background:#fff;color:#1a1a2e;padding:40px 60px;line-height:1.6}",
        'h1{font-size:24px;color:#1a1a2e;border-bottom:3px solid #e85d04;padding-bottom:10px;margin-bottom:8px}',
        'h2{font-size:16px;color:#e85d04;margin:28px 0 12px;padding-bottom:6px;border-bottom:1px solid #eee}',
        'h3{font-size:13px;color:#333;margin:16px 0 8px}',
        '.header{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:4px}',
        '.badge{display:inline-block;padding:6px 16px;border-radius:6px;font-weight:700;font-size:14px;color:#fff}',
        '.badge.approve{background:#22c55e}.badge.reject{background:#ef4444}.badge.conditional{background:#f59e0b}',
        'table{width:100%;border-collapse:collapse;margin:12px 0;font-size:13px}',
        'th,td{padding:8px 12px;border:1px solid #e5e5e5;text-align:left}',
        'th{background:#f8f8f8;font-weight:600;color:#555}',
        'td.pass{color:#22c55e;font-weight:600}td.fail{color:#ef4444;font-weight:600}',
        '.score-box{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;background:#f0f0f0;border-radius:8px;margin:4px}',
        '.score-box .val{font-size:28px;font-weight:800;color:#1a1a2e}.score-box .label{font-size:11px;color:#888}',
        '.agent-row{padding:6px 0;border-bottom:1px solid #f0f0f0;font-size:12px}',
        '.agent-name{font-weight:600;color:#e85d04;display:inline}.agent-layer{color:#aaa;font-size:10px;margin-left:6px}',
        '.footer{margin-top:40px;padding-top:16px;border-top:2px solid #1a1a2e;text-align:center;font-size:11px;color:#999}',
        '.rationale{background:#f9f7f0;padding:12px 16px;border-radius:8px;border-left:4px solid #e85d04;margin:12px 0;font-size:13px}',
        '@media print{body{padding:20px 30px}h2{page-break-before:auto}}',
        '</style></head><body>',
        '',
        '<div class="header"><div><h1>Credit Appraisal Memorandum</h1>',
        '<p style="color:#888;font-size:12px">Generated: ' + now + ' | Mode: Demo | Analysis ID: demo-' + s.id + '</p></div>',
        '<span class="badge ' + badgeClass + '">' + vLabel + '</span></div>',
        '',
        '<h2>1. Company Profile</h2>',
        '<table>',
        '<tr><th>Company Name</th><td>' + s.name + '</td><th>Sector</th><td>' + s.sector + '</td></tr>',
        '<tr><th>Credit Grade</th><td><strong>' + s.credit_grade + '</strong></td><th>Overall Score</th><td><strong>' + s.overall_score + '/100</strong></td></tr>',
        '<tr><th>Probability of Default</th><td>' + (s.probability_of_default * 100).toFixed(2) + '%</td><th>Scoring Method</th><td>' + s.scoring_method + '</td></tr>',
        loanRow,
        '</table>',
        '',
        '<h2>2. Five Cs Assessment</h2>',
        '<div style="display:flex;gap:8px;flex-wrap:wrap;margin:8px 0">',
        '<div class="score-box"><div class="val">' + fiveCs.character + '</div><div class="label">Character</div></div>',
        '<div class="score-box"><div class="val">' + fiveCs.capacity + '</div><div class="label">Capacity</div></div>',
        '<div class="score-box"><div class="val">' + fiveCs.capital + '</div><div class="label">Capital</div></div>',
        '<div class="score-box"><div class="val">' + fiveCs.collateral + '</div><div class="label">Collateral</div></div>',
        '<div class="score-box"><div class="val">' + fiveCs.conditions + '</div><div class="label">Conditions</div></div>',
        '</div>',
        '',
        '<h2>3. Financial Ratios</h2>',
        '<table>',
        '<tr><th>Ratio</th><th>Value</th><th>Benchmark</th><th>Status</th></tr>',
        ratioRows,
        '<tr><td>Revenue</td><td>\u20B9' + fin.revenue + ' Cr</td><td>\u2014</td><td>\u2014</td></tr>',
        '<tr><td>Revenue CAGR</td><td>' + fin.revenue_cagr + '%</td><td>\u2014</td><td>\u2014</td></tr>',
        '</table>',
        '',
        '<h2>4. Compliance &amp; Risk Checks</h2>',
        '<table>',
        '<tr><th>Check</th><th>Result</th><th>Details</th></tr>',
        complianceRows,
        '</table>',
        '',
        '<h2>5. Stress Test Results</h2>',
        '<table>',
        '<tr><th>Metric</th><th>Value</th></tr>',
        stressRows,
        '</table>',
        '<h3>What-If Scenarios</h3>',
        '<table>',
        '<tr><th>Scenario</th><th>Score Impact</th><th>New PD</th><th>New Grade</th><th>Action</th></tr>',
        whatifRows,
        '</table>',
        '',
        '<h2>6. Agent Pipeline Findings</h2>',
        agentRows,
        '',
        '<h2>7. Final Recommendation</h2>',
        '<div class="rationale"><strong>' + vLabel + '</strong> \u2014 ' + s.judge_rationale + '</div>',
        '',
        '<div class="footer">',
        '<p><strong>Credit-Swarm \u2014 AI-Powered Credit Decisioning Platform</strong></p>',
        '<p>This Credit Appraisal Memorandum was auto-generated by a swarm of 18 AI agents.</p>',
        '<p>Document generated on ' + now + ' | Demo Mode | Confidential</p>',
        '</div></body></html>',
    ]

    const htmlContent = htmlParts.join('\n')
    const blob = new Blob([htmlContent], { type: 'text/html;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'CAM_' + s.name.replace(/\s+/g, '_') + '_' + s.credit_grade + '.html'
    link.style.display = 'none'
    document.body.appendChild(link)
    link.click()
    setTimeout(function () {
        document.body.removeChild(link)
        URL.revokeObjectURL(url)
    }, 100)
}
