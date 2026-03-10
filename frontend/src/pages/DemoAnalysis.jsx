import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { DEMO_SCENARIOS, generateDemoTimeline } from '../lib/demoData'
import { downloadDemoCAM } from '../lib/generateCAMReport'
import FiveCsRadar from '../components/FiveCsRadar'
import StressTestPanel from '../components/StressTestPanel'
import {
    Loader2, CheckCircle2, ArrowLeft, FileText, Download,
    Zap, Brain, Search, Shield, Scale, Activity,
    TrendingUp, AlertTriangle, ArrowUpCircle, BarChart3,
    Building2, Target, Percent, DollarSign, Wallet, Layers,
    Bot, ChevronDown, ChevronUp
} from 'lucide-react'

const PIPELINE_STAGES = [
    { key: 'five_cs', label: 'Five Cs', icon: Brain, agentCount: 5 },
    { key: 'research', label: 'Research', icon: Search, agentCount: 3 },
    { key: 'specialists', label: 'Specialists', icon: Shield, agentCount: 6 },
    { key: 'decision', label: 'Decision', icon: Scale, agentCount: 4 },
]

const VERDICT_CONFIG = {
    APPROVE: { label: 'Approved', icon: Shield, color: 'text-green-400', bg: 'bg-green-500/10', border: 'border-green-500/30', glow: 'shadow-green-500/10' },
    REJECT: { label: 'Rejected', icon: AlertTriangle, color: 'text-red-400', bg: 'bg-red-500/10', border: 'border-red-500/30', glow: 'shadow-red-500/10' },
    CONDITIONAL_APPROVE: { label: 'Conditional', icon: TrendingUp, color: 'text-amber-400', bg: 'bg-amber-500/10', border: 'border-amber-500/30', glow: 'shadow-amber-500/10' },
    ESCALATE_SENIOR: { label: 'Escalated', icon: ArrowUpCircle, color: 'text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/30', glow: 'shadow-orange-500/10' },
}

// ─── Score Gauge Component ──────────────────────────────────────────────────
function ScoreGauge({ score, size = 140 }) {
    const pct = Math.min(100, Math.max(0, score || 0))
    const radius = size * 0.36
    const circumference = 2 * Math.PI * radius
    const offset = circumference - (pct / 100) * circumference
    const getColor = (s) => {
        if (s >= 75) return '#22c55e'
        if (s >= 60) return '#f59e0b'
        if (s >= 45) return '#f97316'
        return '#ef4444'
    }
    return (
        <div className="relative" style={{ width: size, height: size }}>
            <svg className="w-full h-full -rotate-90" viewBox={`0 0 ${size} ${size}`}>
                <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={size * 0.06} />
                <circle
                    cx={size / 2} cy={size / 2} r={radius} fill="none"
                    stroke={getColor(pct)} strokeWidth={size * 0.06} strokeLinecap="round"
                    strokeDasharray={circumference} strokeDashoffset={offset}
                    style={{ transition: 'stroke-dashoffset 1.5s ease-out' }}
                />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-3xl font-bold text-white">{Math.round(pct)}</span>
                <span className="text-xs text-slate-500">/100</span>
            </div>
        </div>
    )
}

// ─── Agent Event Row ────────────────────────────────────────────────────────
const LAYER_COLORS = {
    'Meta / Orchestration': { color: 'text-cyan-400', bg: 'bg-cyan-500/8', border: 'border-cyan-500/15', dot: 'bg-cyan-400' },
    'Five Cs Analysis': { color: 'text-orange-400', bg: 'bg-orange-500/8', border: 'border-orange-500/15', dot: 'bg-orange-400' },
    'Research Swarm': { color: 'text-amber-400', bg: 'bg-amber-500/8', border: 'border-amber-500/15', dot: 'bg-amber-400' },
    'Specialist Intelligence': { color: 'text-purple-400', bg: 'bg-purple-500/8', border: 'border-purple-500/15', dot: 'bg-purple-400' },
    'Decision Committee': { color: 'text-teal-400', bg: 'bg-teal-500/8', border: 'border-teal-500/15', dot: 'bg-teal-400' },
}

function CompactAgentEvent({ event, index }) {
    if (!event) return null
    const layer = LAYER_COLORS[event.agent_layer] || LAYER_COLORS['Meta / Orchestration']
    return (
        <motion.div
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.05 * index, duration: 0.2 }}
            className={`flex items-start gap-2.5 p-2.5 rounded-lg ${layer.bg} border ${layer.border}`}
        >
            <div className={`w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0 ${layer.dot}`} />
            <div className="min-w-0 flex-1">
                <div className="flex items-center gap-1.5 mb-0.5">
                    <span className={`text-[11px] font-semibold ${layer.color}`}>{event.agent_name}</span>
                    <span className="text-[9px] text-slate-600 px-1 py-0 rounded bg-[#1A1A1A]">{event.agent_layer}</span>
                </div>
                <p className="text-[12px] text-slate-400 leading-relaxed">{event.data?.finding || 'Processing...'}</p>
            </div>
        </motion.div>
    )
}

// ─── Main Component ─────────────────────────────────────────────────────────
export default function DemoAnalysis() {
    const { scenarioKey } = useParams()
    const navigate = useNavigate()
    const scenario = DEMO_SCENARIOS[scenarioKey]

    const [events, setEvents] = useState([])
    const [isComplete, setIsComplete] = useState(false)
    const [currentStage, setCurrentStage] = useState(0)
    const [agentsDone, setAgentsDone] = useState(0)
    const [showAllAgents, setShowAllAgents] = useState(false)

    useEffect(() => { if (!scenario) navigate('/dashboard') }, [scenario, navigate])

    useEffect(() => {
        if (!scenario) return
        const allEvents = generateDemoTimeline(scenario)
        let index = 0
        const timer = setInterval(() => {
            if (index < allEvents.length) {
                setEvents(prev => [...prev, allEvents[index]])
                setAgentsDone(index + 1)
                // 18 agents: 5 Five Cs → 3 Research → 6 Specialist → 4 Decision
                if (index < 5) setCurrentStage(0)       // Five Cs (0-4)
                else if (index < 8) setCurrentStage(1)  // Research (5-7)
                else if (index < 14) setCurrentStage(2) // Specialist (8-13)
                else setCurrentStage(3)                  // Decision (14-17)
                index++
            } else {
                clearInterval(timer)
                setTimeout(() => setIsComplete(true), 500)
            }
        }, 400)
        return () => clearInterval(timer)
    }, [scenario])

    if (!scenario) return null

    const totalAgents = 18
    const progressPct = Math.round((agentsDone / totalAgents) * 100)
    const vConfig = VERDICT_CONFIG[scenario.verdict] || VERDICT_CONFIG.REJECT
    const VIcon = vConfig.icon

    const demoResult = {
        analysis_id: `demo-${scenario.id}`,
        company_name: scenario.name,
        status: isComplete ? 'complete' : 'processing',
        five_cs_scores: scenario.five_cs_scores,
        overall_score: scenario.overall_score,
        credit_grade: scenario.credit_grade,
        probability_of_default: scenario.probability_of_default,
        scoring_method: scenario.scoring_method,
        verdict: scenario.verdict,
        recommended_loan_amount_cr: scenario.recommended_loan_amount_cr,
        recommended_interest_rate_pct: scenario.recommended_interest_rate_pct,
        judge_rationale: scenario.judge_rationale,
        bias_detected: scenario.bias_detected,
        stress_test_result: scenario.stress_test_result,
        whatif_results: scenario.whatif_results,
    }

    const visibleAgents = showAllAgents ? events : events.slice(-6)

    return (
        <div className="p-4 md:p-6 lg:p-8 max-w-[1400px] mx-auto">

            {/* ─── Hero Header ──────────────────────────────────────────── */}
            <div className="glass rounded-2xl p-6 md:p-8 mb-6 relative overflow-hidden">
                {/* Background glow */}
                <div className="absolute -top-20 -right-20 w-60 h-60 rounded-full opacity-10" style={{ background: `radial-gradient(circle, ${vConfig.color === 'text-green-400' ? '#22c55e' : vConfig.color === 'text-red-400' ? '#ef4444' : '#f59e0b'}, transparent)` }} />

                <button onClick={() => navigate('/dashboard')} className="flex items-center gap-1.5 text-xs text-slate-500 hover:text-white transition-colors mb-4">
                    <ArrowLeft className="w-3.5 h-3.5" /> Back to Dashboard
                </button>

                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-6">
                    {/* Left: Company info */}
                    <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-orange-500/20 to-red-500/20 flex items-center justify-center">
                                <Building2 className="w-5 h-5 text-orange-400" />
                            </div>
                            <div>
                                <h1 className="text-2xl md:text-3xl font-bold text-white">{scenario.name}</h1>
                                <p className="text-sm text-slate-400">{scenario.sector} · <span className="text-orange-400">Demo Mode</span></p>
                            </div>
                        </div>
                        <p className="text-sm text-slate-500 mt-2 max-w-lg">{scenario.description}</p>
                    </div>

                    {/* Center: Score gauge (when complete) */}
                    {isComplete && (
                        <motion.div initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} className="flex flex-col items-center">
                            <ScoreGauge score={scenario.overall_score} size={120} />
                            <span className="text-xs text-slate-500 mt-1">Credit Score</span>
                        </motion.div>
                    )}

                    {/* Right: Verdict + Status */}
                    <div className="flex flex-col items-end gap-3">
                        <div className="flex items-center gap-2">
                            <span className={`px-3 py-1.5 text-sm font-medium rounded-full flex items-center gap-1.5 border ${isComplete
                                ? `${vConfig.bg} ${vConfig.color} ${vConfig.border}`
                                : 'bg-orange-500/10 text-orange-400 border-orange-500/20'
                                }`}>
                                {isComplete ? <CheckCircle2 className="w-3.5 h-3.5" /> : <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                                {isComplete ? 'Complete' : 'Analyzing...'}
                            </span>
                            <span className="px-2 py-1 text-[10px] font-bold rounded-full bg-violet-500/10 text-violet-400 border border-violet-500/20">DEMO</span>
                        </div>
                        {isComplete && (
                            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl border text-sm font-bold ${vConfig.bg} ${vConfig.border} ${vConfig.color} shadow-lg ${vConfig.glow}`}>
                                <VIcon className="w-4 h-4" />
                                {vConfig.label}
                            </motion.div>
                        )}
                        {isComplete && (
                            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex items-center gap-4 mt-1">
                                <div className="text-center">
                                    <p className="text-lg font-bold text-white">{scenario.credit_grade}</p>
                                    <p className="text-[10px] text-slate-500">Grade</p>
                                </div>
                                <div className="w-px h-8 bg-white/10" />
                                <div className="text-center">
                                    <p className="text-lg font-bold text-white">{(scenario.probability_of_default * 100).toFixed(1)}%</p>
                                    <p className="text-[10px] text-slate-500">PD</p>
                                </div>
                                {scenario.recommended_interest_rate_pct && (
                                    <>
                                        <div className="w-px h-8 bg-white/10" />
                                        <div className="text-center">
                                            <p className="text-lg font-bold text-white">{scenario.recommended_interest_rate_pct}%</p>
                                            <p className="text-[10px] text-slate-500">Rate</p>
                                        </div>
                                    </>
                                )}
                            </motion.div>
                        )}
                    </div>
                </div>
            </div>

            {/* ─── Pipeline Progress (during animation) ──────────────────── */}
            <AnimatePresence>
                {!isComplete && (
                    <motion.div exit={{ opacity: 0, height: 0 }} className="glass rounded-xl p-5 mb-6">
                        <div className="flex items-center justify-between mb-3">
                            <div className="flex items-center gap-2">
                                <Bot className="w-4 h-4 text-orange-400 animate-pulse" />
                                <p className="text-sm font-medium text-white">Pipeline Progress</p>
                            </div>
                            <p className="text-sm text-orange-400 font-mono">{agentsDone}/{totalAgents} agents</p>
                        </div>
                        <div className="w-full h-1.5 bg-[#1A1A1A] rounded-full overflow-hidden mb-4">
                            <motion.div className="h-full bg-gradient-to-r from-orange-500 to-red-500 rounded-full" animate={{ width: `${progressPct}%` }} transition={{ duration: 0.3 }} />
                        </div>
                        <div className="grid grid-cols-4 gap-1.5">
                            {PIPELINE_STAGES.map((stage, i) => {
                                const StageIcon = stage.icon
                                const isActive = i === currentStage, isDone = i < currentStage
                                return (
                                    <div key={stage.key} className={`flex items-center justify-center gap-1.5 py-2 px-1 rounded-lg transition-all ${isActive ? 'bg-orange-500/10 border border-orange-500/20' : isDone ? 'opacity-40' : 'opacity-20'}`}>
                                        {isDone ? <CheckCircle2 className="w-3.5 h-3.5 text-green-400" /> : <StageIcon className={`w-3.5 h-3.5 ${isActive ? 'text-orange-400' : 'text-slate-600'}`} />}
                                        <span className={`text-[10px] font-medium ${isActive ? 'text-orange-400' : isDone ? 'text-green-400' : 'text-slate-600'}`}>{stage.label}</span>
                                    </div>
                                )
                            })}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* ─── Main Content ──────────────────────────────────────────── */}
            {isComplete ? (
                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}>

                    {/* Row 1: Five Cs Radar + Financial Ratios + Key Metrics */}
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
                        {/* Five Cs Radar — wider */}
                        <div className="lg:col-span-1">
                            <FiveCsRadar scores={scenario.five_cs_scores} />
                        </div>

                        {/* Financial Ratios */}
                        <div className="glass p-6 rounded-xl lg:col-span-1">
                            <h3 className="text-base font-semibold mb-4 gradient-text-blue flex items-center gap-2">
                                <BarChart3 className="w-4 h-4 text-orange-400" /> Financial Ratios
                            </h3>
                            <div className="space-y-2">
                                {[
                                    { label: 'DSCR', value: scenario.financials.dscr, suffix: 'x', bench: '≥ 1.25x', ok: scenario.financials.dscr >= 1.25 },
                                    { label: 'ICR', value: scenario.financials.icr, suffix: 'x', bench: '≥ 2.0x', ok: scenario.financials.icr >= 2.0 },
                                    { label: 'D/E Ratio', value: scenario.financials.de_ratio, suffix: 'x', bench: '≤ 3.0x', ok: scenario.financials.de_ratio <= 3.0 },
                                    { label: 'TNW', value: `₹${scenario.financials.tnw_cr}`, suffix: ' Cr', bench: '> 0', ok: scenario.financials.tnw_cr > 0 },
                                    { label: 'LTV', value: scenario.financials.ltv_pct, suffix: '%', bench: '≤ 75%', ok: scenario.financials.ltv_pct <= 75 },
                                    { label: 'EBITDA', value: scenario.financials.ebitda_margin_pct, suffix: '%', bench: '≥ 10%', ok: scenario.financials.ebitda_margin_pct >= 10 },
                                ].map(r => (
                                    <div key={r.label} className="flex items-center justify-between py-1.5 px-2.5 rounded-lg bg-[#111] border border-white/[0.04]">
                                        <span className="text-xs text-slate-400">{r.label}</span>
                                        <div className="flex items-center gap-2">
                                            <span className="text-[10px] text-slate-600">{r.bench}</span>
                                            <span className={`text-xs font-bold ${r.ok ? 'text-green-400' : 'text-red-400'}`}>
                                                {typeof r.value === 'number' ? r.value : r.value}{r.suffix}
                                            </span>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* Key Metrics Card */}
                        <div className="glass p-6 rounded-xl lg:col-span-1">
                            <h3 className="text-base font-semibold mb-4 gradient-text-blue flex items-center gap-2">
                                <Target className="w-4 h-4 text-orange-400" /> Key Metrics
                            </h3>
                            <div className="grid grid-cols-2 gap-3">
                                {[
                                    { label: 'Revenue', value: `₹${scenario.financials.revenue} Cr`, icon: DollarSign, highlight: true },
                                    { label: 'Revenue CAGR', value: `${scenario.financials.revenue_cagr}%`, icon: TrendingUp, highlight: scenario.financials.revenue_cagr > 0 },
                                    { label: 'ESG Score', value: `${scenario.esg_score}/100`, icon: Layers },
                                    { label: 'AML Alerts', value: scenario.aml_critical_count, icon: Shield, highlight: scenario.aml_critical_count === 0, bad: scenario.aml_critical_count > 0 },
                                    { label: 'Loan Amount', value: scenario.recommended_loan_amount_cr ? `₹${scenario.recommended_loan_amount_cr} Cr` : 'N/A', icon: Wallet },
                                    { label: 'Interest Rate', value: scenario.recommended_interest_rate_pct ? `${scenario.recommended_interest_rate_pct}%` : 'N/A', icon: Percent },
                                ].map(m => (
                                    <div key={m.label} className="p-3 rounded-lg bg-[#111] border border-white/[0.04] flex flex-col">
                                        <div className="flex items-center gap-1.5 mb-1">
                                            <m.icon className="w-3 h-3 text-slate-600" />
                                            <span className="text-[10px] text-slate-500">{m.label}</span>
                                        </div>
                                        <span className={`text-sm font-bold ${m.bad ? 'text-red-400' : m.highlight ? 'text-white' : 'text-slate-300'}`}>{m.value}</span>
                                    </div>
                                ))}
                            </div>
                            {/* Rationale */}
                            <div className="mt-4 p-3 rounded-lg bg-[#111] border border-white/[0.04]">
                                <p className="text-[10px] text-slate-500 mb-1 font-medium">Judge's Rationale</p>
                                <p className="text-xs text-slate-400 leading-relaxed">{scenario.judge_rationale}</p>
                            </div>
                        </div>
                    </div>

                    {/* Row 2: Agent Timeline (Compact, Full Width) */}
                    <div className="glass rounded-xl p-5 mb-6">
                        <div className="flex items-center justify-between mb-3">
                            <h3 className="text-base font-semibold gradient-text-blue flex items-center gap-2">
                                <Bot className="w-4 h-4 text-orange-400" /> Agent Timeline
                            </h3>
                            <div className="flex items-center gap-2">
                                <span className="text-[10px] text-slate-500 px-2 py-0.5 rounded-full bg-[#1A1A1A]">
                                    {events.length} agents processed
                                </span>
                                <button onClick={() => setShowAllAgents(!showAllAgents)} className="flex items-center gap-1 text-[10px] text-orange-400 hover:text-orange-300 transition-colors">
                                    {showAllAgents ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                                    {showAllAgents ? 'Collapse' : 'Show All'}
                                </button>
                            </div>
                        </div>
                        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-2 max-h-[400px] overflow-y-auto pr-1">
                            {visibleAgents.map((evt, i) => (
                                <CompactAgentEvent key={i} event={evt} index={i} />
                            ))}
                        </div>
                    </div>

                    {/* Row 3: Stress Test + CAM */}
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
                        <div className="lg:col-span-2">
                            <StressTestPanel analysisId={`demo-${scenario.id}`} initialState={demoResult} />
                        </div>
                        <div className="space-y-6">
                            {/* CAM Download — generates real PDF */}
                            <div className="glass p-6 rounded-xl">
                                <h3 className="text-base font-semibold mb-3 gradient-text-blue flex items-center gap-2">
                                    <FileText className="w-4 h-4 text-orange-400" /> Credit Appraisal Memo
                                </h3>
                                <p className="text-xs text-slate-500 mb-4">CAM document generated with complete analysis details, financial ratios, agent findings, and credit recommendation.</p>
                                <div className="flex flex-col gap-2">
                                    <button
                                        onClick={() => downloadDemoCAM(scenario, events)}
                                        className="flex items-center gap-2.5 px-3 py-2.5 rounded-lg bg-orange-500/10 border border-orange-500/20 hover:bg-orange-500/20 transition-all cursor-pointer group w-full text-left"
                                    >
                                        <FileText className="w-4 h-4 text-orange-400" />
                                        <div className="flex-1">
                                            <p className="text-xs font-medium text-white">Download CAM Report</p>
                                            <p className="text-[10px] text-slate-500">.html · Complete Credit Appraisal</p>
                                        </div>
                                        <Download className="w-3.5 h-3.5 text-orange-400 group-hover:scale-110 transition-transform" />
                                    </button>
                                </div>
                            </div>

                            {/* Compliance Summary */}
                            <div className="glass p-6 rounded-xl">
                                <h3 className="text-base font-semibold mb-3 gradient-text-blue flex items-center gap-2">
                                    <Shield className="w-4 h-4 text-orange-400" /> Compliance
                                </h3>
                                <div className="space-y-2">
                                    <div className="flex items-center justify-between py-2 px-3 rounded-lg bg-[#111] border border-white/[0.04]">
                                        <span className="text-xs text-slate-400">Bias Audit</span>
                                        <span className={`text-xs font-bold ${!scenario.bias_detected ? 'text-green-400' : 'text-red-400'}`}>
                                            {!scenario.bias_detected ? '✓ Passed' : '✗ Issues'}
                                        </span>
                                    </div>
                                    <div className="flex items-center justify-between py-2 px-3 rounded-lg bg-[#111] border border-white/[0.04]">
                                        <span className="text-xs text-slate-400">AML/KYC</span>
                                        <span className={`text-xs font-bold ${scenario.aml_critical_count === 0 ? 'text-green-400' : 'text-red-400'}`}>
                                            {scenario.aml_critical_count === 0 ? '✓ Clear' : `✗ ${scenario.aml_critical_count} Alerts`}
                                        </span>
                                    </div>
                                    <div className="flex items-center justify-between py-2 px-3 rounded-lg bg-[#111] border border-white/[0.04]">
                                        <span className="text-xs text-slate-400">Forensic Check</span>
                                        <span className={`text-xs font-bold ${scenario.forensic_critical_count === 0 ? 'text-green-400' : 'text-red-400'}`}>
                                            {scenario.forensic_critical_count === 0 ? '✓ Clean' : `✗ ${scenario.forensic_critical_count} Issues`}
                                        </span>
                                    </div>
                                    <div className="flex items-center justify-between py-2 px-3 rounded-lg bg-[#111] border border-white/[0.04]">
                                        <span className="text-xs text-slate-400">Benford's Law</span>
                                        <span className={`text-xs font-bold ${scenario.benfords_result.result === 'NORMAL' ? 'text-green-400' : 'text-red-400'}`}>
                                            {scenario.benfords_result.result === 'NORMAL' ? '✓ Normal' : '✗ Suspicious'}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </motion.div>
            ) : (
                /* ─── Loading State Grid ────────────────────────────────── */
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                    <div className="lg:col-span-2 glass rounded-xl p-5">
                        <h3 className="text-base font-semibold mb-3 gradient-text-blue flex items-center gap-2">
                            <Bot className="w-4 h-4 text-orange-400" /> Agent Timeline
                        </h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-2 max-h-[50vh] overflow-y-auto pr-1">
                            {events.map((evt, i) => (
                                <CompactAgentEvent key={i} event={evt} index={i} />
                            ))}
                        </div>
                        {events.length === 0 && (
                            <div className="flex flex-col items-center justify-center py-12 text-slate-600">
                                <Bot className="w-8 h-8 mb-2 animate-pulse" />
                                <p className="text-sm">Agents starting...</p>
                            </div>
                        )}
                    </div>
                    <div className="space-y-6">
                        <div className="glass p-6 rounded-xl">
                            <h3 className="text-base font-semibold mb-4 gradient-text-blue">Five Cs Assessment</h3>
                            <div className="flex items-center justify-center py-8"><Loader2 className="w-6 h-6 text-primary animate-spin" /></div>
                        </div>
                        <div className="glass p-6 rounded-xl">
                            <h3 className="text-base font-semibold mb-4 gradient-text-blue">Verdict</h3>
                            <div className="flex items-center justify-center py-8"><Loader2 className="w-6 h-6 text-primary animate-spin" /></div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}
