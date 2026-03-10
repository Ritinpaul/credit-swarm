import { motion } from 'framer-motion'
import { Bot, Search, AlertCircle, Scale, ShieldCheck, ArrowDown, Database, Cpu, Zap, Activity, ChevronRight, Layers, Sparkles, Network, Brain } from 'lucide-react'

/* ── Animation presets ──────────────────────────────────────────────────── */
const containerVariants = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.12, delayChildren: 0.15 } }
}
const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    show: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 250, damping: 22 } }
}

/* ── Pipeline Layers data (UNCHANGED) ───────────────────────────────────── */
const PIPELINE_LAYERS = [
    {
        id: "L1", title: "Foundation", subtitle: "Five Cs Assessment",
        desc: "Ingests financials to score traditional credit dimensions.",
        icon: Database,
        gradient: "from-orange-500 to-amber-500", glowColor: "rgba(255,107,53,0.3)", borderColor: "border-orange-500/30",
        agents: ["Character", "Capacity", "Capital", "Collateral", "Conditions"]
    },
    {
        id: "L2", title: "Exploration", subtitle: "Research Swarm",
        desc: "Hunts for market signals, red flags, and verifies facts.",
        icon: Search,
        gradient: "from-red-500 to-rose-500", glowColor: "rgba(239,68,68,0.3)", borderColor: "border-red-500/30",
        agents: ["Optimist", "Pessimist", "Fact-Checker"]
    },
    {
        id: "L3", title: "Deep Dive", subtitle: "Specialist Intelligence",
        desc: "Evaluates niche risk vectors often missed by humans.",
        icon: Zap,
        gradient: "from-violet-500 to-purple-500", glowColor: "rgba(139,92,246,0.3)", borderColor: "border-violet-500/30",
        agents: ["ESG Risk", "AML/KYC", "Forensic Accounting", "Sector Stress", "Entity Graph Builder", "Primary Insight Portal"]
    },
    {
        id: "L4", title: "Resolution", subtitle: "Decision Committee & ML",
        desc: "XGBoost+LightGBM ensemble feeds an adversarial debate.",
        icon: Scale,
        gradient: "from-cyan-500 to-blue-500", glowColor: "rgba(6,182,212,0.3)", borderColor: "border-cyan-500/30",
        agents: ["ML Scoring Engine", "Prosecutor", "Defense", "Judge"]
    },
    {
        id: "L5", title: "Oversight", subtitle: "Meta Layer",
        desc: "Ensures RBI compliance and generates the final CAM.",
        icon: ShieldCheck,
        gradient: "from-emerald-500 to-teal-500", glowColor: "rgba(16,185,129,0.3)", borderColor: "border-emerald-500/30",
        agents: ["Constitutional Bias Auditor", "CAM Generator"]
    }
]

const TECH_STACK = [
    { name: 'LangGraph', category: 'orchestration' },
    { name: 'FastAPI', category: 'backend' },
    { name: 'React', category: 'frontend' },
    { name: 'Mistral', category: 'LLM' },
    { name: 'Groq / LLaMA 3', category: 'LLM' },
    { name: 'XGBoost', category: 'ML' },
    { name: 'LightGBM', category: 'ML' },
]

const STATS = [
    { value: "18", label: "AI Agents" },
    { value: "5", label: "Cognitive Layers" },
    { value: "<2m", label: "Analysis Time" },
    { value: "99.2%", label: "Accuracy" },
]

/* ── Layer Card Component ────────────────────────────────────────── */
function LayerCard({ layer, index }) {
    const Icon = layer.icon
    return (
        <motion.div variants={itemVariants} className="group relative">
            {/* Glow effect on hover */}
            <div className="absolute -inset-1 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-500 blur-xl pointer-events-none"
                style={{ background: `radial-gradient(circle, ${layer.glowColor}, transparent 70%)` }} />

            <div className={`relative rounded-2xl border ${layer.borderColor} bg-[#111111]/80 backdrop-blur-sm p-6 h-full transition-all duration-300 group-hover:border-opacity-60 overflow-hidden`}>
                {/* Top gradient line */}
                <div className={`absolute top-0 inset-x-0 h-[2px] bg-gradient-to-r ${layer.gradient} opacity-60 group-hover:opacity-100 transition-opacity`} />

                {/* Layer number badge */}
                <div className="flex items-start justify-between mb-5">
                    <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${layer.gradient} flex items-center justify-center shadow-lg group-hover:scale-110 transition-transform duration-300`}>
                        <Icon className="w-6 h-6 text-white" />
                    </div>
                    <div className={`w-10 h-10 rounded-full bg-gradient-to-br ${layer.gradient} flex items-center justify-center text-sm font-bold text-white shadow-lg`}>
                        {layer.id}
                    </div>
                </div>

                {/* Title */}
                <div className="mb-3">
                    <h3 className="text-lg font-bold text-white mb-0.5">{layer.title}</h3>
                    <p className="text-sm font-medium text-slate-400">{layer.subtitle}</p>
                </div>

                {/* Description */}
                <p className="text-sm text-slate-500 leading-relaxed mb-5">{layer.desc}</p>

                {/* Agent pills */}
                <div className="flex flex-wrap gap-2">
                    {layer.agents.map(agent => (
                        <span key={agent} className="px-3 py-1.5 text-xs font-medium bg-white/[0.04] border border-white/[0.08] text-slate-300 rounded-lg hover:bg-white/[0.08] hover:border-white/[0.12] transition-colors cursor-default">
                            {agent}
                        </span>
                    ))}
                </div>

                {/* Subtle corner glow */}
                <div className="absolute -bottom-10 -right-10 w-40 h-40 rounded-full opacity-0 group-hover:opacity-30 transition-opacity duration-500 blur-2xl pointer-events-none"
                    style={{ background: layer.glowColor }} />
            </div>
        </motion.div>
    )
}

/* ── Flow Connector ───────────────────────────────────────────────── */
function FlowConnector({ fromGradient, toGradient }) {
    return (
        <motion.div variants={itemVariants} className="flex items-center justify-center py-2">
            <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full bg-gradient-to-r ${fromGradient}`} />
                <div className="w-20 h-px bg-gradient-to-r from-white/20 via-white/10 to-white/20 relative">
                    <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/40 to-transparent animate-shimmer" style={{ backgroundSize: '200% 100%' }} />
                </div>
                <ArrowDown className="w-4 h-4 text-white/30" />
                <div className="w-20 h-px bg-gradient-to-r from-white/20 via-white/10 to-white/20" />
                <div className={`w-2 h-2 rounded-full bg-gradient-to-r ${toGradient}`} />
            </div>
        </motion.div>
    )
}

export default function About() {
    return (
        <div className="relative overflow-hidden">
            {/* ── Background Glows ──────────────────────────────────────── */}
            <div className="absolute inset-0 pointer-events-none overflow-hidden">
                <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-orange-600/5 rounded-full blur-[200px]" />
                <div className="absolute top-[40%] right-0 w-[400px] h-[400px] bg-violet-600/5 rounded-full blur-[180px]" />
                <div className="absolute bottom-[20%] left-0 w-[400px] h-[400px] bg-red-600/5 rounded-full blur-[180px]" />
            </div>

            <div className="relative z-10 max-w-6xl mx-auto px-6 py-12">

                {/* ── Hero Header ──────────────────────────────────────────── */}
                <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="text-center mb-16">
                    <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-orange-500/10 border border-orange-500/20 mb-6">
                        <Layers className="w-3.5 h-3.5 text-orange-400" />
                        <span className="text-xs font-medium text-orange-300 tracking-wide">5 Cognitive Layers</span>
                    </div>
                    <h1 className="text-4xl md:text-6xl font-bold mb-5 tracking-tight">
                        <span className="text-white">System </span>
                        <span className="bg-gradient-to-r from-orange-400 via-red-400 to-violet-400 bg-clip-text text-transparent">Architecture</span>
                    </h1>
                    <p className="text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
                        Credit-Swarm orchestrates <strong className="text-white">18 autonomous agents</strong> across 5 distinct cognitive layers, combining deterministic ML models with LLM reasoning.
                    </p>
                </motion.div>

                {/* ── Stats Bar ─────────────────────────────────────────────── */}
                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="mb-20">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        {STATS.map((s, i) => (
                            <div key={i} className="text-center p-5 rounded-2xl bg-white/[0.02] border border-white/[0.06] hover:border-orange-500/20 transition-colors">
                                <div className="text-3xl font-bold text-white mb-1">{s.value}</div>
                                <div className="text-xs text-slate-500 uppercase tracking-widest font-medium">{s.label}</div>
                            </div>
                        ))}
                    </div>
                </motion.div>

                {/* ── Pipeline Flow Header ──────────────────────────────────── */}
                <motion.div initial={{ opacity: 0 }} whileInView={{ opacity: 1 }} viewport={{ once: true }} className="text-center mb-12">
                    <h2 className="text-2xl md:text-3xl font-bold text-white mb-3">
                        The Intelligence Pipeline
                    </h2>
                    <p className="text-slate-500 max-w-lg mx-auto">From document ingestion to final verdict — every step is automated, explainable, and auditable.</p>
                </motion.div>

                {/* ── Pipeline Layers Grid ──────────────────────────────────── */}
                <motion.div variants={containerVariants} initial="hidden" whileInView="show" viewport={{ once: true, amount: 0.1 }}>
                    {/* Top row: L1 + L2 */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-5 mb-4">
                        <LayerCard layer={PIPELINE_LAYERS[0]} index={0} />
                        <LayerCard layer={PIPELINE_LAYERS[1]} index={1} />
                    </div>

                    {/* Flow Connector */}
                    <FlowConnector fromGradient="from-orange-500 to-red-500" toGradient="from-violet-500 to-purple-500" />

                    {/* Center: L3 (full width - the largest layer) */}
                    <div className="mb-4">
                        <LayerCard layer={PIPELINE_LAYERS[2]} index={2} />
                    </div>

                    {/* Flow Connector */}
                    <FlowConnector fromGradient="from-violet-500 to-purple-500" toGradient="from-cyan-500 to-emerald-500" />

                    {/* Bottom row: L4 + L5 */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                        <LayerCard layer={PIPELINE_LAYERS[3]} index={3} />
                        <LayerCard layer={PIPELINE_LAYERS[4]} index={4} />
                    </div>
                </motion.div>

                {/* ── Decorative flow line between layers ──────────────── */}
                <motion.div initial={{ opacity: 0 }} whileInView={{ opacity: 1 }} viewport={{ once: true }} className="my-20">
                    <div className="h-px w-full bg-gradient-to-r from-transparent via-white/10 to-transparent" />
                </motion.div>

                {/* ── Tech Stack Section ──────────────────────────────── */}
                <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} className="mb-16">
                    <div className="text-center mb-10">
                        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-violet-500/10 border border-violet-500/20 mb-5">
                            <Cpu className="w-3.5 h-3.5 text-violet-400" />
                            <span className="text-xs font-medium text-violet-300">Tech Stack</span>
                        </div>
                        <h2 className="text-2xl md:text-3xl font-bold text-white mb-3">
                            Built With Modern Infrastructure
                        </h2>
                        <p className="text-slate-500 max-w-lg mx-auto">Enterprise-grade tools powering intelligent credit analysis at scale.</p>
                    </div>
                    <div className="flex flex-wrap items-center justify-center gap-4">
                        {TECH_STACK.map(tech => (
                            <motion.div key={tech.name} whileHover={{ scale: 1.05, y: -2 }}
                                className="group px-5 py-3 bg-[#111111] border border-white/[0.06] rounded-xl flex items-center gap-3 hover:border-orange-500/20 transition-all duration-300 cursor-default">
                                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-orange-500/20 to-red-500/20 flex items-center justify-center group-hover:from-orange-500/30 group-hover:to-red-500/30 transition-colors">
                                    <Cpu className="w-4 h-4 text-orange-400" />
                                </div>
                                <div>
                                    <p className="text-sm font-semibold text-white">{tech.name}</p>
                                    <p className="text-[10px] text-slate-600 uppercase tracking-wider">{tech.category}</p>
                                </div>
                            </motion.div>
                        ))}
                    </div>
                </motion.div>

                {/* ── Bottom CTA ──────────────────────────────────────── */}
                <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}>
                    <div className="relative text-center p-10 rounded-3xl border border-white/[0.06] bg-white/[0.02] overflow-hidden">
                        <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-orange-500/40 to-transparent" />
                        <div className="absolute -top-20 left-1/2 -translate-x-1/2 w-[400px] h-[200px] bg-orange-600/5 rounded-full blur-[100px] pointer-events-none" />
                        <div className="relative z-10">
                            <Network className="w-10 h-10 text-orange-400 mx-auto mb-4" />
                            <h3 className="text-2xl font-bold text-white mb-3">See It In Action</h3>
                            <p className="text-slate-400 max-w-md mx-auto mb-6">Upload your first document and watch 18 agents collaborate in real-time.</p>
                            <a href="/dashboard" className="inline-flex items-center gap-2 px-8 py-3.5 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-400 hover:to-red-400 text-white rounded-full font-semibold transition-all shadow-glow-sm hover:shadow-glow group">
                                Try It Now
                                <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                            </a>
                        </div>
                    </div>
                </motion.div>
            </div>
        </div>
    )
}
