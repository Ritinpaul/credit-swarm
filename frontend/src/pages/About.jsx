import { motion } from 'framer-motion'
import { Bot, Search, AlertCircle, Scale, ShieldCheck, ArrowDown, Database, Cpu, Zap, Activity } from 'lucide-react'

const container = {
    hidden: { opacity: 0 },
    show: {
        opacity: 1,
        transition: { staggerChildren: 0.1 }
    }
}

const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0 }
}

const PIPELINE_LAYERS = [
    {
        id: "L1",
        title: "Foundation: Five Cs Assessment",
        desc: "Ingests financials to score traditional credit dimensions.",
        icon: Database,
        color: "text-emerald-400",
        bg: "bg-emerald-500/10 border-emerald-500/20",
        agents: ["Character", "Capacity", "Capital", "Collateral", "Conditions"]
    },
    {
        id: "L2",
        title: "Exploration: Research Swarm",
        desc: "Hunts for market signals, red flags, and verifies facts.",
        icon: Search,
        color: "text-amber-400",
        bg: "bg-amber-500/10 border-amber-500/20",
        agents: ["Optimist", "Pessimist", "Fact-Checker"]
    },
    {
        id: "L3",
        title: "Deep Dive: Specialist Intelligence",
        desc: "Evaluates niche risk vectors often missed by humans.",
        icon: Zap,
        color: "text-purple-400",
        bg: "bg-purple-500/10 border-purple-500/20",
        agents: ["ESG Risk", "AML/KYC", "Forensic Accounting", "Sector Stress", "Entity Graph Builder", "Primary Insight Portal"]
    },
    {
        id: "L4",
        title: "Resolution: Decision Committee & ML",
        desc: "XGBoost+LightGBM ensemble feeds an adversarial debate.",
        icon: Scale,
        color: "text-blue-400",
        bg: "bg-blue-500/10 border-blue-500/20",
        agents: ["ML Scoring Engine", "Prosecutor", "Defense", "Judge"]
    },
    {
        id: "L5",
        title: "Oversight: Meta Layer",
        desc: "Ensures RBI compliance and generates the final CAM.",
        icon: ShieldCheck,
        color: "text-cyan-400",
        bg: "bg-cyan-500/10 border-cyan-500/20",
        agents: ["Constitutional Bias Auditor", "CAM Generator"]
    }
]

export default function About() {
    return (
        <div className="p-8 max-w-5xl mx-auto min-h-screen">
            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="text-center mb-12">
                <h2 className="text-4xl md:text-5xl font-bold mb-4">
                    <span className="text-slate-100">System </span>
                    <span className="gradient-text drop-shadow-lg">Architecture</span>
                </h2>
                <p className="text-slate-400 max-w-2xl mx-auto text-lg">
                    Intelli-Credit orchestrates <strong className="text-slate-200">18 autonomous agents</strong> across 5 distinct cognitive layers, combining deterministic ML models with LLM reasoning.
                </p>
            </motion.div>

            <motion.div
                className="space-y-4 relative"
                variants={container}
                initial="hidden"
                animate="show"
            >
                {/* Connecting Line */}
                <div className="absolute left-8 md:left-1/2 top-4 bottom-4 w-1 bg-slate-800/80 -translate-x-1/2 z-0 hidden md:block rounded-full"></div>
                <div className="absolute left-8 md:left-1/2 top-4 bottom-4 w-1 bg-gradient-to-b from-blue-500/50 via-purple-500/50 to-emerald-500/50 -translate-x-1/2 z-0 hidden md:block rounded-full opacity-50"></div>

                {PIPELINE_LAYERS.map((layer, index) => (
                    <motion.div key={layer.id} variants={item} className="relative z-10 w-full flex flex-col md:flex-row items-center justify-between gap-8 py-4">

                        {/* Left Side (Even/Odd alignment for desktop) */}
                        <div className={`w-full md:w-5/12 ${index % 2 === 0 ? 'md:text-right md:order-1' : 'md:text-left md:order-3'}`}>
                            <div className={`glass p-6 rounded-2xl border ${layer.bg} hover:border-slate-500/50 transition-colors`}>
                                <div className={`flex items-center gap-3 mb-3 ${index % 2 === 0 ? 'md:flex-row-reverse' : ''}`}>
                                    <div className={`p-2 rounded-lg bg-slate-900/50 border border-slate-700/50`}>
                                        <layer.icon className={`w-5 h-5 ${layer.color}`} />
                                    </div>
                                    <h3 className="text-lg font-semibold text-slate-200">{layer.title}</h3>
                                </div>
                                <p className="text-sm text-slate-400 mb-4">{layer.desc}</p>

                                <div className={`flex flex-wrap gap-2 ${index % 2 === 0 ? 'md:justify-end' : 'justify-start'}`}>
                                    {layer.agents.map(agent => (
                                        <span key={agent} className="px-2.5 py-1 text-xs font-medium bg-slate-800/80 border border-slate-700/50 text-slate-300 rounded-md">
                                            {agent}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        </div>

                        {/* Center Node */}
                        <div className="shrink-0 w-16 flex flex-col items-center justify-center md:order-2 hidden md:flex relative z-10">
                            <div className="w-12 h-12 rounded-full bg-slate-900 border-4 border-slate-800 flex items-center justify-center relative shadow-xl">
                                <span className={`font-bold ${layer.color}`}>{layer.id}</span>
                            </div>
                            {index < PIPELINE_LAYERS.length - 1 && (
                                <ArrowDown className="w-5 h-5 text-slate-600 absolute -bottom-8" />
                            )}
                        </div>
                    </motion.div>
                ))}
            </motion.div>

            <motion.div variants={item} initial="hidden" animate="show" className="mt-16 text-center">
                <div className="inline-block glass p-6 rounded-2xl border-slate-700/50">
                    <h3 className="text-lg font-semibold text-slate-200 mb-4">Core Technologies</h3>
                    <div className="flex flex-wrap items-center justify-center gap-4">
                        {['LangGraph', 'FastAPI', 'React', 'Mistral', 'Groq / LLaMA 3', 'XGBoost', 'LightGBM'].map(tech => (
                            <div key={tech} className="px-4 py-2 bg-slate-800/80 border border-slate-700 rounded-lg text-sm font-medium text-slate-300 flex items-center gap-2">
                                <Cpu className="w-4 h-4 text-slate-500" />
                                {tech}
                            </div>
                        ))}
                    </div>
                </div>
            </motion.div>
        </div>
    )
}
