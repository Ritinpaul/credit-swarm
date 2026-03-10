import React, { useState } from 'react'
import { runStressTest, runWhatIfScenarios } from '../lib/api'
import { Activity, Zap, Loader2, AlertTriangle, TrendingDown } from 'lucide-react'
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
    Cell, ReferenceLine
} from 'recharts'

export default function StressTestPanel({ analysisId, initialState }) {
    const [activeTab, setActiveTab] = useState('montecarlo')

    const [loadingStress, setLoadingStress] = useState(false)
    const [stressData, setStressData] = useState(initialState?.stress_test_result || null)
    const [stressError, setStressError] = useState('')

    const [loadingWhatif, setLoadingWhatif] = useState(false)
    const [whatifData, setWhatifData] = useState(initialState?.whatif_results || null)
    const [whatifError, setWhatifError] = useState('')

    const handleRunStress = async () => {
        setLoadingStress(true)
        setStressError('')
        try {
            const res = await runStressTest(analysisId)
            setStressData(res.results || res)
        } catch (err) {
            setStressError(err.message)
        } finally {
            setLoadingStress(false)
        }
    }

    const handleRunWhatif = async () => {
        setLoadingWhatif(true)
        setWhatifError('')
        try {
            const res = await runWhatIfScenarios(analysisId)
            setWhatifData(res.scenarios || res)
        } catch (err) {
            setWhatifError(err.message)
        } finally {
            setLoadingWhatif(false)
        }
    }

    // --- Render Monte Carlo ---
    const renderMonteCarlo = () => {
        if (!stressData && !loadingStress) {
            return (
                <div className="text-center py-12">
                    <Activity className="w-12 h-12 text-orange-800 mx-auto mb-4" />
                    <p className="text-slate-400 mb-6 max-w-md mx-auto">
                        Simulate 1,000 cash flow scenarios perturbing DSCR, D/E, LTV, and Revenue CAGR based on SME historical volatility to find Probability of Downgrade.
                    </p>
                    <button
                        onClick={handleRunStress}
                        className="px-6 py-2.5 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-400 hover:to-red-400 rounded-lg font-semibold transition-colors shadow-glow-sm hover:shadow-glow"
                    >
                        Run 1000x Simulation
                    </button>
                </div>
            )
        }

        if (loadingStress) {
            return (
                <div className="flex flex-col items-center justify-center py-16 text-orange-400">
                    <Loader2 className="w-8 h-8 animate-spin mb-4" />
                    <span>Running Monte Carlo Engine...</span>
                </div>
            )
        }

        if (stressError) {
            return <div className="text-red-400 p-4 bg-red-500/10 rounded-lg">{stressError}</div>
        }

        // Prepare chart data for PD distribution essentially (bar chart of percentiles)
        const chartData = [
            { name: 'Base case', pd: stressData.base_pd * 100, color: '#FF6B35' },
            { name: 'P50 (Median)', pd: stressData.p50_pd * 100, color: '#FF8C42' },
            { name: 'P95 (Severe)', pd: stressData.p95_pd * 100, color: '#f59e0b' }, // amber
            { name: 'Worst Obs.', pd: stressData.worst_case_pd * 100, color: '#ef4444' }, // red
        ]

        return (
            <div className="space-y-6 animate-in fade-in slide-in-from-bottom-2">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <MetricBox label="Downgrade Prob" value={`${stressData.prob_downgrade_pct}%`} alert={stressData.prob_downgrade_pct > 15} />
                    <MetricBox label="Base Grade" value={stressData.base_grade} />
                    <MetricBox label="P95 Grade" value={_pdToGrade(stressData.p95_pd)} />
                    <MetricBox label="Worst Case Grade" value={stressData.worst_case_grade} alert={stressData.worst_case_grade === 'D'} />
                </div>

                <div className="glass p-5 rounded-xl border border-white/[0.06]">
                    <h4 className="text-sm font-semibold text-slate-300 mb-6">Probability of Default (PD) Distribution tails</h4>
                    <div className="h-64 w-full">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={chartData} margin={{ top: 20, right: 30, left: 0, bottom: 5 }}>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,107,53,0.12)" vertical={false} />
                                <XAxis dataKey="name" stroke="#94a3b8" fontSize={12} tickLine={false} />
                                <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} tickFormatter={(val) => `${val.toFixed(1)}%`} />
                                <Tooltip
                                    cursor={{ fill: 'rgba(255,107,53,0.05)' }}
                                    contentStyle={{ backgroundColor: '#1A1A1A', borderColor: 'rgba(255,255,255,0.06)', color: '#f8fafc' }}
                                    formatter={(val) => [`${val.toFixed(2)}%`, 'Default Probability']}
                                />
                                <ReferenceLine y={stressData.base_pd * 100} stroke="#FF6B35" strokeDasharray="3 3" strokeOpacity={0.3} />
                                <Bar dataKey="pd" radius={[4, 4, 0, 0]} maxBarSize={60}>
                                    {chartData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={entry.color} />
                                    ))}
                                </Bar>
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>
        )
    }

    // --- Render What If ---
    const renderWhatif = () => {
        if (!whatifData && !loadingWhatif) {
            return (
                <div className="text-center py-12">
                    <Zap className="w-12 h-12 text-amber-800 mx-auto mb-4" />
                    <p className="text-slate-400 mb-6 max-w-md mx-auto">
                        Apply deterministic macro-economic shocks (rate hikes, revenue crashes) to observe non-linear grade migration.
                    </p>
                    <button
                        onClick={handleRunWhatif}
                        className="px-6 py-2.5 bg-amber-600 hover:bg-amber-500 rounded-lg font-semibold transition-colors"
                    >
                        Run Scenario Matrix
                    </button>
                </div>
            )
        }

        if (loadingWhatif) {
            return (
                <div className="flex flex-col items-center justify-center py-16 text-amber-400">
                    <Loader2 className="w-8 h-8 animate-spin mb-4" />
                    <span>Applying shock matrix...</span>
                </div>
            )
        }

        if (whatifError) {
            return <div className="text-red-400 p-4 bg-red-500/10 rounded-lg">{whatifError}</div>
        }

        return (
            <div className="animate-in fade-in slide-in-from-bottom-2 overflow-x-auto">
                <table className="w-full text-left border-collapse">
                    <thead>
                        <tr className="border-b border-white/[0.06] bg-[#1A1A1A]">
                            <th className="p-4 font-semibold text-slate-300">Shock Scenario</th>
                            <th className="p-4 font-semibold text-slate-300">Score Δ</th>
                            <th className="p-4 font-semibold text-slate-300">New PD</th>
                            <th className="p-4 font-semibold text-slate-300">Grade</th>
                            <th className="p-4 font-semibold text-slate-300">Prescribed Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {whatifData.map((w, idx) => (
                            <tr key={idx} className="border-b border-white/[0.04] hover:bg-white/[0.02] transition-colors">
                                <td className="p-4">
                                    <div className="font-medium text-white">{w.name}</div>
                                    <div className="text-xs text-slate-500 mt-1 line-clamp-1">{w.description}</div>
                                </td>
                                <td className="p-4">
                                    <span className={`inline-flex items-center gap-1 ${w.score_delta < -5 ? 'text-red-400' : 'text-amber-400'}`}>
                                        <TrendingDown className="w-3 h-3" />
                                        {w.score_delta}
                                    </span>
                                </td>
                                <td className="p-4 text-slate-300">{(w.new_pd * 100).toFixed(2)}%</td>
                                <td className="p-4">
                                    <span className={`px-2 py-1 rounded text-xs font-bold ${w.new_grade >= 'A' ? 'bg-green-500/20 text-green-400' :
                                        w.new_grade >= 'BB' ? 'bg-amber-500/20 text-amber-400' :
                                            'bg-red-500/20 text-red-400'
                                        }`}>
                                        {w.new_grade}
                                    </span>
                                </td>
                                <td className="p-4">
                                    <div className="flex items-center gap-2">
                                        {w.recommended_action !== 'MONITOR' && <AlertTriangle className="w-4 h-4 text-amber-500" />}
                                        <span className="text-sm text-slate-300">{w.recommended_action}</span>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        )
    }

    return (
        <div className="glass rounded-2xl border border-white/[0.06] mt-8 overflow-hidden">
            <div className="flex border-b border-white/[0.06]">
                <button
                    onClick={() => setActiveTab('montecarlo')}
                    className={`flex-1 py-4 font-semibold text-sm transition-colors border-b-2 ${activeTab === 'montecarlo'
                        ? 'border-orange-500 text-orange-400 bg-orange-500/5'
                        : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-white/[0.02]'
                        }`}
                >
                    <div className="flex items-center justify-center gap-2">
                        <Activity className="w-4 h-4" />
                        Monte Carlo Stress (Nx1000)
                    </div>
                </button>
                <button
                    onClick={() => setActiveTab('whatif')}
                    className={`flex-1 py-4 font-semibold text-sm transition-colors border-b-2 ${activeTab === 'whatif'
                        ? 'border-amber-500 text-amber-400 bg-amber-500/5'
                        : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-white/[0.02]'
                        }`}
                >
                    <div className="flex items-center justify-center gap-2">
                        <Zap className="w-4 h-4" />
                        Deterministic What-If Shocks
                    </div>
                </button>
            </div>

            <div className="p-6">
                {activeTab === 'montecarlo' ? renderMonteCarlo() : renderWhatif()}
            </div>
        </div>
    )
}

function MetricBox({ label, value, alert }) {
    return (
        <div className={`p-4 rounded-xl border ${alert ? 'bg-red-500/10 border-red-500/30' : 'bg-[#1A1A1A] border-white/[0.06]'}`}>
            <div className="text-xs text-slate-400 mb-1">{label}</div>
            <div className={`text-2xl font-bold ${alert ? 'text-red-400' : 'text-white'}`}>
                {value}
            </div>
        </div>
    )
}

// Simple helper on UI side since backend doesn't return grade for every P-level dynamically
function _pdToGrade(pd) {
    if (pd < 0.01) return 'AAA'
    if (pd < 0.02) return 'AA'
    if (pd < 0.05) return 'A'
    if (pd < 0.10) return 'BBB'
    if (pd < 0.15) return 'BB'
    if (pd < 0.25) return 'B'
    if (pd < 0.50) return 'CCC'
    return 'D'
}
