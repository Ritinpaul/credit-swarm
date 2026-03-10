import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import { Brain, Shield, BarChart3, Scale, ArrowRight, Activity, Users, FileText } from 'lucide-react'

const containerVariants = {
    hidden: { opacity: 0 },
    show: {
        opacity: 1,
        transition: { staggerChildren: 0.15 }
    }
}

const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    show: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
}

const STATS = [
    { label: "AI Agents", value: "18", icon: Brain, color: "text-blue-400" },
    { label: "Data Layers", value: "5", icon: Layers, color: "text-purple-400" },
    { label: "Deep Analysis", value: "<2m", icon: Activity, color: "text-emerald-400" },
    { label: "Zero Bias", value: "100%", icon: Scale, color: "text-amber-400" },
]

function Layers(props) {
    return (
        <svg
            {...props}
            xmlns="http://www.w3.org/2000/svg"
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
        >
            <path d="M12 2L2 7l10 5 10-5-10-5Z" />
            <path d="m2 17 10 5 10-5" />
            <path d="m2 12 10 5 10-5" />
        </svg>
    )
}

export default function Landing() {
    return (
        <div className="relative min-h-[calc(100vh-64px)] overflow-hidden flex flex-col items-center justify-center p-6">
            {/* Background Orbs */}
            <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-blue-600/20 rounded-full blur-[120px] mix-blend-screen animate-blob" />
            <div className="absolute top-1/3 right-1/4 w-96 h-96 bg-purple-600/20 rounded-full blur-[120px] mix-blend-screen animate-blob animation-delay-2000" />
            <div className="absolute -bottom-32 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-emerald-600/10 rounded-full blur-[150px] mix-blend-screen animate-blob animation-delay-4000" />

            <motion.div
                className="relative z-10 max-w-5xl mx-auto w-full"
                variants={containerVariants}
                initial="hidden"
                animate="show"
            >
                <div className="text-center mb-16">
                    <motion.div variants={itemVariants} className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-800/50 border border-slate-700/50 mb-6">
                        <span className="flex h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></span>
                        <span className="text-xs font-medium text-slate-300">Phase 3.2 ML Engine Live</span>
                    </motion.div>

                    <motion.h1
                        variants={itemVariants}
                        className="text-5xl md:text-7xl font-bold tracking-tight mb-6"
                    >
                        <span className="text-slate-100">The Ultimate </span>
                        <span className="gradient-text drop-shadow-lg">AI Credit Brain</span>
                    </motion.h1>

                    <motion.p
                        variants={itemVariants}
                        className="text-lg md:text-xl text-slate-400 max-w-2xl mx-auto mb-10 leading-relaxed"
                    >
                        Eliminate human bias and automate hundreds of hours of manual underwriting. Our adversarial swarm of 18 specialist agents analyzes, debates, and scores SMEs with unprecedented accuracy.
                    </motion.p>

                    <motion.div variants={itemVariants} className="flex flex-col sm:flex-row items-center justify-center gap-4">
                        <Link to="/dashboard" className="px-8 py-4 bg-primary hover:bg-primary-light text-white rounded-xl font-medium transition-all shadow-glow-sm hover:shadow-glow flex items-center gap-2 w-full sm:w-auto justify-center group">
                            Start Analysis
                            <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                        </Link>
                        <Link to="/about" className="px-8 py-4 bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 rounded-xl font-medium transition-colors w-full sm:w-auto justify-center flex items-center">
                            Explore Architecture
                        </Link>
                    </motion.div>
                </div>

                {/* Stats Grid */}
                <motion.div variants={itemVariants} className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-4xl mx-auto mb-16">
                    {STATS.map((stat, i) => (
                        <div key={i} className="glass p-6 rounded-2xl flex flex-col items-center justify-center text-center group hover:bg-slate-800/50 transition-colors">
                            <stat.icon className={`w-8 h-8 mb-3 ${stat.color} opacity-80 group-hover:opacity-100 group-hover:scale-110 transition-all`} />
                            <div className="text-3xl font-bold text-slate-100 mb-1">{stat.value}</div>
                            <div className="text-xs uppercase tracking-wider text-slate-500 font-semibold">{stat.label}</div>
                        </div>
                    ))}
                </motion.div>

                {/* Layer Preview */}
                <motion.div variants={itemVariants} className="glass rounded-2xl p-8 max-w-4xl mx-auto border-t border-slate-700/50 relative overflow-hidden">
                    <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-blue-500/50 to-transparent" />
                    <div className="text-center mb-8">
                        <h3 className="text-xl font-semibold text-slate-200">Adversarial Multi-Agent Pipeline</h3>
                        <p className="text-sm text-slate-400 mt-2">Watch AI agents debate to reach the ultimate verdict.</p>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 relative">
                        {/* Connecting Line */}
                        <div className="hidden sm:block absolute top-[45%] inset-x-10 h-0.5 bg-slate-800 -z-10"></div>
                        <div className="hidden sm:block absolute top-[45%] left-10 w-2/3 h-0.5 bg-gradient-to-r from-blue-500/50 to-purple-500/50 -z-10 animate-pulse"></div>

                        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800 flex flex-col items-center text-center z-10 shadow-lg">
                            <div className="w-12 h-12 bg-emerald-500/10 rounded-full flex items-center justify-center mb-4 border border-emerald-500/20">
                                <FileText className="w-6 h-6 text-emerald-400" />
                            </div>
                            <h4 className="font-semibold text-slate-200 mb-1">1. Ingest & Core</h4>
                            <p className="text-xs text-slate-400">Five Cs evaluation across all dimensions.</p>
                        </div>

                        <div className="bg-slate-900/80 p-5 rounded-xl border border-blue-500/30 flex flex-col items-center text-center z-10 shadow-lg transform sm:-translate-y-2 relative">
                            <div className="absolute -inset-0.5 bg-gradient-to-r from-blue-500 to-purple-500 rounded-xl blur opacity-20"></div>
                            <div className="relative w-full h-full flex flex-col items-center text-center bg-slate-900/80 rounded-xl p-5">
                                <div className="w-12 h-12 bg-blue-500/10 rounded-full flex items-center justify-center mb-4 border border-blue-500/20">
                                    <Users className="w-6 h-6 text-blue-400" />
                                </div>
                                <h4 className="font-semibold text-slate-200 mb-1">2. Debate Swarm</h4>
                                <p className="text-xs text-slate-400">Prosecutor & Defense argue the case.</p>
                            </div>
                        </div>

                        <div className="bg-slate-900/80 p-5 rounded-xl border border-slate-800 flex flex-col items-center text-center z-10 shadow-lg">
                            <div className="w-12 h-12 bg-amber-500/10 rounded-full flex items-center justify-center mb-4 border border-amber-500/20">
                                <Scale className="w-6 h-6 text-amber-400" />
                            </div>
                            <h4 className="font-semibold text-slate-200 mb-1">3. Final Judgment</h4>
                            <p className="text-xs text-slate-400">Judge renders verdict & CAM generation.</p>
                        </div>
                    </div>
                </motion.div>
            </motion.div>
        </div>
    )
}
