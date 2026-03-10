import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { getDemoScenarios, runDemoScenario } from '../lib/api'
import { Play, Loader2, Info } from 'lucide-react'

export default function DemoScenarios() {
    const navigate = useNavigate()
    const [scenarios, setScenarios] = useState([])
    const [loadingId, setLoadingId] = useState(null)
    const [error, setError] = useState('')

    useEffect(() => {
        async function loadScenarios() {
            try {
                const data = await getDemoScenarios()
                setScenarios(data.scenarios || [])
            } catch (err) {
                console.error('Failed to load demo scenarios:', err)
            }
        }
        loadScenarios()
    }, [])

    const handleRun = async (scenarioKey) => {
        setLoadingId(scenarioKey)
        setError('')
        try {
            const result = await runDemoScenario(scenarioKey)
            navigate(`/analysis/${result.analysis_id}`)
        } catch (err) {
            setError(err.message || 'Failed to start demo scenario')
            setLoadingId(null)
        }
    }

    if (scenarios.length === 0) return null

    // Helper to map backend color config to actual CSS classes
    const getColorClasses = (color) => {
        switch (color) {
            case 'green': return 'bg-green-500/10 border-green-500/30 hover:border-green-400 text-green-400'
            case 'red': return 'bg-red-500/10 border-red-500/30 hover:border-red-400 text-red-400'
            case 'amber': return 'bg-amber-500/10 border-amber-500/30 hover:border-amber-400 text-amber-400'
            default: return 'bg-slate-800 border-border hover:border-primary text-primary'
        }
    }

    return (
        <div className="glass rounded-2xl p-8 max-w-5xl mx-auto mt-8">
            <div className="flex items-center gap-3 mb-6">
                <div className="w-10 h-10 rounded-xl bg-blue-500/20 flex items-center justify-center">
                    <Play className="w-5 h-5 text-blue-400" />
                </div>
                <div>
                    <h3 className="text-xl font-semibold">Dry-Run Demo Scenarios</h3>
                    <p className="text-sm text-slate-400">Instantly run fully populated pipeline states</p>
                </div>
            </div>

            {error && (
                <div className="mb-4 px-4 py-3 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                    {error}
                </div>
            )}

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                {scenarios.map((s) => {
                    const colorClass = getColorClasses(s.color)
                    const isRunning = loadingId === s.key

                    return (
                        <div key={s.id} className={`rounded-xl border p-5 flex flex-col transition-all group ${colorClass}`}>
                            <h4 className="font-bold text-slate-200 mb-2 truncate" title={s.name}>{s.name}</h4>
                            <p className="text-xs text-slate-400 mb-6 flex-1 leading-relaxed">
                                {s.description}
                            </p>

                            <button
                                onClick={() => handleRun(s.key)}
                                disabled={!!loadingId}
                                className="flex items-center justify-center gap-2 w-full py-2.5 rounded-lg bg-slate-900/50 border border-transparent group-hover:border-current/30 text-sm font-semibold transition-all disabled:opacity-50"
                            >
                                {isRunning ? (
                                    <>
                                        <Loader2 className="w-4 h-4 animate-spin" />
                                        Injecting...
                                    </>
                                ) : (
                                    <>
                                        <Play className="w-4 h-4 fill-current" />
                                        Run Pipeline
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
