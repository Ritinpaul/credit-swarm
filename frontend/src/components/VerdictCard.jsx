import { Shield, TrendingUp, AlertTriangle, ArrowUpCircle } from 'lucide-react'

const VERDICT_CONFIG = {
    APPROVE: {
        label: 'Approved',
        icon: Shield,
        classes: 'bg-green-500/10 border-green-500/30 text-green-400',
        glow: 'verdict-approve',
    },
    CONDITIONAL_APPROVE: {
        label: 'Conditionally Approved',
        icon: AlertTriangle,
        classes: 'bg-amber-500/10 border-amber-500/30 text-amber-400',
        glow: 'verdict-conditional',
    },
    REJECT: {
        label: 'Rejected',
        icon: AlertTriangle,
        classes: 'bg-red-500/10 border-red-500/30 text-red-400',
        glow: 'verdict-reject',
    },
    ESCALATE_SENIOR: {
        label: 'Escalated',
        icon: ArrowUpCircle,
        classes: 'bg-blue-500/10 border-blue-500/30 text-blue-400',
        glow: '',
    },
}

function ScoreGauge({ score }) {
    const pct = Math.min(100, Math.max(0, score || 0))
    const circumference = 2 * Math.PI * 40
    const offset = circumference - (pct / 100) * circumference

    const getColor = (s) => {
        if (s >= 75) return '#22c55e'
        if (s >= 60) return '#f59e0b'
        if (s >= 45) return '#f97316'
        return '#ef4444'
    }

    return (
        <div className="relative w-28 h-28 mx-auto">
            <svg className="w-full h-full -rotate-90" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="40" fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="8" />
                <circle
                    cx="50" cy="50" r="40" fill="none"
                    stroke={getColor(pct)}
                    strokeWidth="8"
                    strokeLinecap="round"
                    strokeDasharray={circumference}
                    strokeDashoffset={offset}
                    style={{ transition: 'stroke-dashoffset 1.2s ease-out' }}
                />
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-2xl font-bold text-slate-100">{Math.round(pct)}</span>
                <span className="text-xs text-slate-400">/100</span>
            </div>
        </div>
    )
}

export default function VerdictCard({ result }) {
    if (!result) return null

    const config = VERDICT_CONFIG[result.verdict] || VERDICT_CONFIG.REJECT
    const Icon = config.icon

    return (
        <div className={`glass p-6 rounded-xl ${config.glow}`}>
            <h3 className="text-lg font-semibold mb-4 gradient-text-blue">Verdict & Score</h3>

            {/* Verdict Badge */}
            <div className={`inline-flex items-center gap-2 px-4 py-2 rounded-full border text-sm font-semibold mb-5 ${config.classes}`}>
                <Icon className="w-4 h-4" />
                {config.label}
            </div>

            {/* Score Gauge */}
            <ScoreGauge score={result.overall_score} />

            {/* Metrics */}
            <div className="grid grid-cols-2 gap-3 mt-5 text-sm">
                <div className="bg-slate-800/40 rounded-lg p-3 border border-border">
                    <p className="text-slate-400 text-xs mb-0.5">Credit Grade</p>
                    <p className="font-semibold text-slate-200 text-lg">{result.credit_grade || 'N/A'}</p>
                </div>
                <div className="bg-slate-800/40 rounded-lg p-3 border border-border">
                    <p className="text-slate-400 text-xs mb-0.5">Default Prob</p>
                    <p className="font-semibold text-slate-200 text-lg">
                        {result.probability_of_default != null
                            ? `${(result.probability_of_default * 100).toFixed(1)}%`
                            : 'N/A'}
                    </p>
                </div>
                <div className="bg-slate-800/40 rounded-lg p-3 border border-border">
                    <p className="text-slate-400 text-xs mb-0.5">Loan Amount</p>
                    <p className="font-semibold text-slate-200">
                        {result.recommended_loan_amount_cr != null
                            ? `₹${result.recommended_loan_amount_cr} Cr`
                            : 'N/A'}
                    </p>
                </div>
                <div className="bg-slate-800/40 rounded-lg p-3 border border-border">
                    <p className="text-slate-400 text-xs mb-0.5">Interest Rate</p>
                    <p className="font-semibold text-slate-200">
                        {result.recommended_interest_rate_pct != null
                            ? `${result.recommended_interest_rate_pct}%`
                            : 'N/A'}
                    </p>
                </div>
            </div>

            {/* Rationale */}
            {result.judge_rationale && (
                <div className="mt-5 p-3 rounded-lg bg-slate-800/30 border border-border">
                    <p className="text-xs text-slate-400 mb-1 font-medium">Judge's Rationale</p>
                    <p className="text-sm text-slate-300 leading-relaxed">{result.judge_rationale}</p>
                </div>
            )}
        </div>
    )
}
