import { Bot, CheckCircle2, AlertCircle, Search, Scale, ShieldCheck } from 'lucide-react'

const LAYER_CONFIG = {
    'Five Cs Analysis': { color: 'text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/20', icon: CheckCircle2 },
    'Research Swarm': { color: 'text-amber-400', bg: 'bg-amber-500/10', border: 'border-amber-500/20', icon: Search },
    'Specialist Intelligence': { color: 'text-purple-400', bg: 'bg-purple-500/10', border: 'border-purple-500/20', icon: AlertCircle },
    'Decision Committee': { color: 'text-teal-400', bg: 'bg-teal-500/10', border: 'border-teal-500/20', icon: Scale },
    'Meta / Orchestration': { color: 'text-cyan-400', bg: 'bg-cyan-500/10', border: 'border-cyan-500/20', icon: ShieldCheck },
}

function EventCard({ event }) {
    if (!event || !event.agent_layer) return null
    const layer = LAYER_CONFIG[event.agent_layer] || LAYER_CONFIG['Meta / Orchestration']
    const Icon = layer.icon

    const findingText = event.data?.finding
        || event.data?.message
        || event.data?.verdict_summary
        || event.data?.audit_statement
        || (typeof event.data === 'string' ? event.data : null)

    return (
        <div className={`flex gap-3 p-3 rounded-lg ${layer.bg} border ${layer.border}`}>
            <div className="flex-shrink-0 mt-0.5">
                <Icon className={`w-4 h-4 ${layer.color}`} />
            </div>
            <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2 mb-1">
                    <span className={`text-xs font-semibold ${layer.color}`}>{event.agent_name}</span>
                    <span className="text-[10px] text-slate-500 px-1.5 py-0.5 rounded bg-[#1A1A1A]">
                        {event.agent_layer}
                    </span>
                </div>
                {findingText ? (
                    <p className="text-sm text-slate-300 leading-relaxed">{findingText}</p>
                ) : (
                    <p className="text-sm text-slate-400 italic">
                        {event.event_type === 'agent_started' ? 'Agent started processing...' : JSON.stringify(event.data)}
                    </p>
                )}
            </div>
        </div>
    )
}

export default function AgentTimeline({ events }) {
    if (!events || events.length === 0) {
        return (
            <div className="glass p-6 rounded-xl">
                <h3 className="text-lg font-semibold mb-4 gradient-text-blue">Agent Timeline</h3>
                <div className="flex flex-col items-center justify-center py-12 text-slate-500">
                    <Bot className="w-8 h-8 mb-3 animate-pulse" />
                    <p className="text-sm">Waiting for agents to start...</p>
                </div>
            </div>
        )
    }

    return (
        <div className="glass p-6 rounded-xl">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-lg font-semibold gradient-text-blue">Agent Timeline</h3>
                <span className="text-xs text-slate-500 px-2 py-1 rounded-full bg-[#1A1A1A] border border-white/[0.06]">
                    {events.length} events
                </span>
            </div>
            <div className="space-y-2 max-h-[50vh] overflow-y-auto pr-1">
                {events.map((evt, i) => (
                    <EventCard key={i} event={evt} />
                ))}
            </div>
        </div>
    )
}
