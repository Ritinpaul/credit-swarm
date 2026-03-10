import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { useAgentStream } from '../hooks/useAgentStream'
import { getAnalysis } from '../lib/api'
import FiveCsRadar from '../components/FiveCsRadar'
import VerdictCard from '../components/VerdictCard'
import CamDownload from '../components/CamDownload'
import AgentTimeline from '../components/AgentTimeline'
import StressTestPanel from '../components/StressTestPanel'
import { Loader2, CheckCircle2, XCircle } from 'lucide-react'

const POLL_INTERVAL = 3000

export default function Analysis() {
    const { id } = useParams()
    const { events, connected } = useAgentStream(id)
    const [result, setResult] = useState(null)
    const [polling, setPolling] = useState(true)

    // Poll for results
    useEffect(() => {
        if (!id || !polling) return

        let timer
        const poll = async () => {
            try {
                const data = await getAnalysis(id)
                setResult(data)
                if (data.status === 'complete' || data.status === 'failed') {
                    setPolling(false)
                }
            } catch {
                // ignore polling errors
            }
        }

        poll()
        timer = setInterval(poll, POLL_INTERVAL)
        return () => clearInterval(timer)
    }, [id, polling])

    const isComplete = result?.status === 'complete'
    const isFailed = result?.status === 'failed'
    const isRunning = !isComplete && !isFailed

    return (
        <div className="p-8 max-w-7xl mx-auto">
            {/* Header */}
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-end mb-6 gap-3">
                <div>
                    <h2 className="text-3xl font-bold gradient-text">
                        {result?.company_name || 'Analysis'}
                    </h2>
                    <p className="text-slate-400 text-sm mt-1">
                        Analysis ID: <code className="text-primary">{id}</code>
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    {/* Status Badge */}
                    <span className={`px-3 py-1.5 text-sm font-medium rounded-full flex items-center gap-1.5 ${isComplete
                        ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                        : isFailed
                            ? 'bg-red-500/10 text-red-400 border border-red-500/20'
                            : 'bg-orange-500/10 text-orange-400 border border-orange-500/20'
                        }`}>
                        {isComplete ? <CheckCircle2 className="w-3.5 h-3.5" /> : isFailed ? <XCircle className="w-3.5 h-3.5" /> : <Loader2 className="w-3.5 h-3.5 animate-spin" />}
                        {isComplete ? 'Complete' : isFailed ? 'Failed' : (result?.status || 'Processing...')}
                    </span>

                    {/* WebSocket Status */}
                    <span className={`px-2.5 py-1 text-xs font-medium rounded-full ${connected
                        ? 'bg-green-500/10 text-green-400 border border-green-500/20'
                        : 'bg-red-500/10 text-red-500 border border-red-500/20'
                        }`}>
                        {connected ? 'WS Live' : 'WS Off'}
                    </span>
                </div>
            </div>

            {/* Processing State */}
            {isRunning && (
                <div className="glass p-6 rounded-xl mb-6 flex items-center gap-4">
                    <div className="agent-active w-3 h-3 rounded-full bg-primary flex-shrink-0" />
                    <div>
                        <p className="text-slate-200 font-medium">Pipeline Running</p>
                        <p className="text-sm text-slate-400">
                            18 agents are analyzing the documents. Results will appear automatically.
                        </p>
                    </div>
                </div>
            )}

            {/* Error State */}
            {isFailed && (
                <div className="glass p-6 rounded-xl mb-6 border border-red-500/20 bg-red-500/5">
                    <p className="text-red-400 font-medium">Analysis Failed</p>
                    <p className="text-sm text-slate-400 mt-1">{result?.error_detail || 'An unknown error occurred.'}</p>
                </div>
            )}

            {/* Main Layout */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                {/* Left Column — Timeline */}
                <div className="lg:col-span-2">
                    <AgentTimeline events={events} />
                </div>

                {/* Right Column — Results */}
                <div className="space-y-6">
                    {isComplete && (
                        <>
                            <FiveCsRadar scores={result?.five_cs_scores} />
                            <VerdictCard result={result} />
                            <StressTestPanel analysisId={id} initialState={result} />
                            <CamDownload result={result} />
                        </>
                    )}

                    {isRunning && (
                        <>
                            <div className="glass p-6 rounded-xl">
                                <h3 className="text-lg font-semibold mb-4 gradient-text-blue">Five Cs Assessment</h3>
                                <div className="flex items-center justify-center py-8">
                                    <Loader2 className="w-6 h-6 text-primary animate-spin" />
                                </div>
                            </div>
                            <div className="glass p-6 rounded-xl">
                                <h3 className="text-lg font-semibold mb-4 gradient-text-blue">Verdict</h3>
                                <div className="flex items-center justify-center py-8">
                                    <Loader2 className="w-6 h-6 text-primary animate-spin" />
                                </div>
                            </div>
                        </>
                    )}
                </div>
            </div>
        </div>
    )
}
