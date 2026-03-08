import { useParams } from 'react-router-dom'
import { useAgentStream } from '../hooks/useAgentStream'

export default function Analysis() {
    const { id } = useParams()
    const { events, connected } = useAgentStream(id)

    return (
        <div className="p-8">
            <div className="flex justify-between items-end mb-6">
                <h2 className="text-3xl font-semibold">Analysis Deep-Dive</h2>
                <span className={`px-3 py-1 text-sm font-medium rounded-full ${connected ? 'bg-green-500/10 text-green-400 border border-green-500/20' : 'bg-red-500/10 text-red-500 border border-red-500/20'}`}>
                    {connected ? 'WebSocket Connected' : 'Disconnected'}
                </span>
            </div>
            <p className="text-slate-400 mb-8">Analysis ID: <code className="text-primary">{id}</code></p>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <div className="glass p-6 rounded-xl lg:col-span-2">
                    <h3 className="text-xl font-medium mb-4">Live Agent Feed</h3>
                    <div className="space-y-3 max-h-[60vh] overflow-y-auto">
                        {events.length === 0 ? <p className="text-slate-500 italic">Waiting for events...</p> : null}
                        {events.map((evt, i) => (
                            <div key={i} className="p-3 bg-slate-800/50 rounded border border-border">
                                <div className="text-xs text-slate-400 font-mono mb-1">{evt.agent_layer} &rsaquo; {evt.agent_name}</div>
                                <div className="text-sm">{JSON.stringify(evt.data)}</div>
                            </div>
                        ))}
                    </div>
                </div>

                <div className="space-y-6">
                    <div className="glass p-6 rounded-xl">
                        <h3 className="text-xl font-medium mb-4">5Cs Radar</h3>
                        {/* Recharts radar chart will go here in Phase 4 */}
                    </div>
                    <div className="glass p-6 rounded-xl">
                        <h3 className="text-xl font-medium mb-4">Verdict</h3>
                        {/* Judge verdict card will go here */}
                    </div>
                </div>
            </div>
        </div>
    )
}
