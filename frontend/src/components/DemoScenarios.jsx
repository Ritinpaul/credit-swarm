import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getDemoScenarios } from '../lib/api'
import { getDemoScenarioList } from '../lib/demoData'
import { Play, Loader2, Zap, Shield, AlertTriangle, TrendingUp } from 'lucide-react'

export default function DemoScenarios() {
    const navigate = useNavigate()
    const [scenarios, setScenarios] = useState([])
    const [loadingId, setLoadingId] = useState(null)
    const [mode, setMode] = useState('detecting') // 'detecting' | 'online' | 'offline'

    useEffect(() => {
        async function loadScenarios() {
            try {
                const data = await getDemoScenarios()
                setScenarios(data.scenarios || [])
                setMode('online')
            } catch {
                // Backend not reachable — use offline demo data
                setScenarios(getDemoScenarioList())
                setMode('offline')
            }
        }
        loadScenarios()
    }, [])

    const handleRun = async (scenarioKey) => {
        setLoadingId(scenarioKey)
        if (mode === 'online') {
            try {
                const { runDemoScenario } = await import('../lib/api')
                const result = await runDemoScenario(scenarioKey)
                navigate(`/analysis/${result.analysis_id}`)
            } catch {
                // Fallback to offline demo
                navigate(`/demo/${scenarioKey}`)
            }
        } else {
            // Offline mode - navigate to demo page
            setTimeout(() => navigate(`/demo/${scenarioKey}`), 300)
        }
    }

    if (scenarios.length === 0 && mode === 'detecting') {
        return (
            <div className="glass rounded-2xl p-8 max-w-5xl mx-auto mt-8">
                <div className="flex items-center justify-center gap-3 py-6">
                    <Loader2 className="w-5 h-5 text-orange-400 animate-spin" />
                    <span className="text-slate-400">Loading demo scenarios...</span>
                </div>
            </div>
        )
    }

    if (scenarios.length === 0) return null

    const getVerdictConfig = (scenario) => {
        const verdict = scenario.verdict || (scenario.color === 'green' ? 'APPROVE' : scenario.color === 'red' ? 'REJECT' : 'CONDITIONAL')
        switch (verdict) {
            case 'APPROVE': return { label: 'Approve', icon: Shield, badge: 'bg-green-500/10 text-green-400 border-green-500/30' }
            case 'REJECT': return { label: 'Reject', icon: AlertTriangle, badge: 'bg-red-500/10 text-red-400 border-red-500/30' }
            default: return { label: 'Conditional', icon: TrendingUp, badge: 'bg-amber-500/10 text-amber-400 border-amber-500/30' }
        }
    }

    const getCardClasses = (color) => {
        switch (color) {
            case 'green': return { border: 'border-green-500/20', hoverBorder: 'hover:border-green-400/40', gradient: 'from-green-500/5 to-transparent', glow: '0 0 40px rgba(34,197,94,0.05)' }
            case 'red': return { border: 'border-red-500/20', hoverBorder: 'hover:border-red-400/40', gradient: 'from-red-500/5 to-transparent', glow: '0 0 40px rgba(239,68,68,0.05)' }
            case 'amber': return { border: 'border-amber-500/20', hoverBorder: 'hover:border-amber-400/40', gradient: 'from-amber-500/5 to-transparent', glow: '0 0 40px rgba(245,158,11,0.05)' }
            default: return { border: 'border-orange-500/20', hoverBorder: 'hover:border-orange-400/40', gradient: 'from-orange-500/5 to-transparent', glow: '0 0 40px rgba(255,107,53,0.05)' }
        }
    }

    return (
        <div className="glass rounded-2xl p-8 max-w-5xl mx-auto mt-8">
            <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-orange-500/20 to-red-500/20 flex items-center justify-center">
                        <Zap className="w-5 h-5 text-orange-400" />
                    </div>
                    <div>
                        <h3 className="text-xl font-semibold text-white">Demo Scenarios</h3>
                        <p className="text-sm text-slate-400">Pre-baked pipeline runs for instant demonstration</p>
                    </div>
                </div>
                <span className={`px-2.5 py-1 text-xs font-medium rounded-full border ${mode === 'online'
                    ? 'bg-green-500/10 text-green-400 border-green-500/20'
                    : 'bg-violet-500/10 text-violet-400 border-violet-500/20'
                    }`}>
                    {mode === 'online' ? '● Live Backend' : '● Offline Demo'}
                </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                {scenarios.map((s) => {
                    const vConfig = getVerdictConfig(s)
                    const VIcon = vConfig.icon
                    const cardColors = getCardClasses(s.color)
                    const isRunning = loadingId === s.key

                    return (
                        <div key={s.id} className={`relative rounded-xl border ${cardColors.border} ${cardColors.hoverBorder} bg-gradient-to-b ${cardColors.gradient} p-5 flex flex-col transition-all group cursor-pointer`}
                            style={{ boxShadow: cardColors.glow }}
                            onClick={() => !loadingId && handleRun(s.key)}
                        >
                            {/* Header */}
                            <div className="flex items-start justify-between mb-3">
                                <div>
                                    <h4 className="font-bold text-white text-lg leading-tight">{s.name}</h4>
                                    {s.subtitle && <p className="text-xs text-slate-500 mt-0.5">{s.subtitle}</p>}
                                </div>
                                <span className={`px-2 py-0.5 text-[10px] font-bold rounded-full border ${vConfig.badge} flex items-center gap-1`}>
                                    <VIcon className="w-3 h-3" />
                                    {vConfig.label}
                                </span>
                            </div>

                            {/* Description */}
                            <p className="text-xs text-slate-400 mb-4 flex-1 leading-relaxed">
                                {s.description}
                            </p>

                            {/* Score + Grade preview */}
                            {s.score != null && (
                                <div className="flex items-center gap-3 mb-4">
                                    <div className="px-3 py-1.5 rounded-lg bg-[#1A1A1A] border border-white/[0.06] text-center flex-1">
                                        <p className="text-[10px] text-slate-500">Score</p>
                                        <p className="text-base font-bold text-white">{s.score}/100</p>
                                    </div>
                                    <div className="px-3 py-1.5 rounded-lg bg-[#1A1A1A] border border-white/[0.06] text-center flex-1">
                                        <p className="text-[10px] text-slate-500">Grade</p>
                                        <p className="text-base font-bold text-white">{s.grade}</p>
                                    </div>
                                </div>
                            )}

                            {/* Run button */}
                            <button
                                disabled={!!loadingId}
                                className="flex items-center justify-center gap-2 w-full py-2.5 rounded-lg bg-[#1A1A1A] border border-white/[0.06] group-hover:border-orange-500/30 text-sm font-semibold transition-all disabled:opacity-50 text-white"
                            >
                                {isRunning ? (
                                    <>
                                        <Loader2 className="w-4 h-4 animate-spin text-orange-400" />
                                        <span className="text-orange-400">Launching...</span>
                                    </>
                                ) : (
                                    <>
                                        <Play className="w-4 h-4 fill-orange-400 text-orange-400" />
                                        Run Full Pipeline
                                    </>
                                )}
                            </button>
                        </div>
                    )
                })}
            </div>
        </div>
    )
}
