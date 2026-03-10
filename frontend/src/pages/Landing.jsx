import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'
import {
    Brain, Shield, BarChart3, Scale, ArrowRight, Activity,
    Users, FileText, TrendingUp, Search, Zap, CheckCircle2,
    Database, Eye, Sparkles, Lock, Globe, Cpu, Target, Gauge
} from 'lucide-react'

const containerVariants = {
    hidden: { opacity: 0 },
    show: { opacity: 1, transition: { staggerChildren: 0.12, delayChildren: 0.1 } }
}
const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    show: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 300, damping: 24 } }
}
const floatVariants = (delay = 0) => ({
    hidden: { opacity: 0, scale: 0.8 },
    show: { opacity: 1, scale: 1, transition: { delay, type: "spring", stiffness: 200, damping: 20 } }
})

const FLOATING_CARDS = [
    { title: "Five Cs Engine", items: ["Character — 87/100", "Capacity — 72/100", "Capital — 91/100"], icon: Database, position: "top-[8%] left-[2%]", delay: 0.3, animClass: "animate-float-slow" },
    { title: "Risk Analytics", chart: true, icon: BarChart3, position: "top-[5%] right-[2%]", delay: 0.5, animClass: "animate-float-slow animation-delay-2000" },
    { title: "Debate Swarm", items: [{ text: "Prosecutor: High leverage risk", type: "warn" }, { text: "Defense: Strong cash reserves", type: "ok" }], icon: Users, position: "bottom-[15%] left-[0%]", delay: 0.7, animClass: "animate-float-slow animation-delay-4000" },
    { title: "Verdict", verdict: true, icon: Shield, position: "bottom-[12%] right-[0%]", delay: 0.9, animClass: "animate-float-slow animation-delay-2000" },
]

const PIPELINE = [
    { icon: FileText, title: "Ingest", desc: "Upload financials & documents", gradient: "from-orange-500 to-amber-500", bg: "bg-orange-500/10", border: "border-orange-500/20", iconColor: "text-orange-400", glow: "rgba(255,107,53,0.3)" },
    { icon: Search, title: "Research Swarm", desc: "AI agents debate & fact-check", gradient: "from-red-500 to-rose-500", bg: "bg-red-500/10", border: "border-red-500/20", iconColor: "text-red-400", glow: "rgba(239,68,68,0.3)" },
    { icon: Zap, title: "Specialist Intel", desc: "ESG, AML, Forensic analysis", gradient: "from-violet-500 to-purple-500", bg: "bg-violet-500/10", border: "border-violet-500/20", iconColor: "text-violet-400", glow: "rgba(139,92,246,0.3)" },
    { icon: Scale, title: "Judgment", desc: "Adversarial verdict & scoring", gradient: "from-cyan-500 to-blue-500", bg: "bg-cyan-500/10", border: "border-cyan-500/20", iconColor: "text-cyan-400", glow: "rgba(6,182,212,0.3)" },
    { icon: Eye, title: "CAM Report", desc: "Credit Appraisal Memo generated", gradient: "from-emerald-500 to-teal-500", bg: "bg-emerald-500/10", border: "border-emerald-500/20", iconColor: "text-emerald-400", glow: "rgba(16,185,129,0.3)" },
]

const FEATURES = [
    { icon: Brain, title: "18 Autonomous Agents", desc: "Each specialized in a unique domain — from forensic accounting to ESG risk assessment.", gradient: "from-orange-500/20 via-amber-500/10 to-transparent", borderGlow: "hover:border-orange-500/40 hover:shadow-[0_0_30px_rgba(255,107,53,0.15)]", iconGradient: "from-orange-500 to-amber-500" },
    { icon: Shield, title: "Zero Bias Guarantee", desc: "Constitutional bias auditor ensures every verdict is fair, compliant, and transparent.", gradient: "from-red-500/20 via-rose-500/10 to-transparent", borderGlow: "hover:border-red-500/40 hover:shadow-[0_0_30px_rgba(239,68,68,0.15)]", iconGradient: "from-red-500 to-rose-500" },
    { icon: Gauge, title: "ML Scoring Engine", desc: "XGBoost + LightGBM ensemble with SHAP explainability for every prediction.", gradient: "from-violet-500/20 via-purple-500/10 to-transparent", borderGlow: "hover:border-violet-500/40 hover:shadow-[0_0_30px_rgba(139,92,246,0.15)]", iconGradient: "from-violet-500 to-purple-500" },
    { icon: Target, title: "Adversarial Debate", desc: "Prosecutor vs Defense — an adversarial debate system for bulletproof decisions.", gradient: "from-cyan-500/20 via-blue-500/10 to-transparent", borderGlow: "hover:border-cyan-500/40 hover:shadow-[0_0_30px_rgba(6,182,212,0.15)]", iconGradient: "from-cyan-500 to-blue-500" },
    { icon: Globe, title: "Market Intelligence", desc: "Real-time signals, news analysis, and sector stress testing baked into every report.", gradient: "from-emerald-500/20 via-teal-500/10 to-transparent", borderGlow: "hover:border-emerald-500/40 hover:shadow-[0_0_30px_rgba(16,185,129,0.15)]", iconGradient: "from-emerald-500 to-teal-500" },
    { icon: Lock, title: "RBI Compliant", desc: "Built-in regulatory compliance checks for Indian banking standards and guidelines.", gradient: "from-amber-500/20 via-yellow-500/10 to-transparent", borderGlow: "hover:border-amber-500/40 hover:shadow-[0_0_30px_rgba(245,158,11,0.15)]", iconGradient: "from-amber-500 to-yellow-500" },
]

const STATS = [
    { label: "AI Agents", value: "18", icon: Brain, gradient: "from-orange-500 to-red-500" },
    { label: "Analysis Time", value: "<2m", icon: Activity, gradient: "from-red-500 to-rose-500" },
    { label: "Accuracy", value: "99.2%", icon: TrendingUp, gradient: "from-violet-500 to-purple-500" },
    { label: "Zero Bias", value: "100%", icon: Scale, gradient: "from-cyan-500 to-blue-500" },
]

function MiniBarChart() {
    const bars = [35, 55, 45, 70, 60, 80, 65]
    return (
        <div className="flex items-end gap-1.5 h-16 mt-2">
            {bars.map((h, i) => (
                <motion.div key={i} className="flex-1 rounded-sm bg-gradient-to-t from-orange-600 to-orange-400"
                    initial={{ height: 0 }} animate={{ height: `${h}%` }}
                    transition={{ delay: 1 + i * 0.1, duration: 0.5, ease: "easeOut" }}
                />
            ))}
        </div>
    )
}

function FloatingCard({ card }) {
    const Icon = card.icon
    return (
        <motion.div variants={floatVariants(card.delay)} className={`absolute ${card.position} z-20 w-[220px] ${card.animClass}`}>
            <div className="glass-card rounded-xl p-4 shadow-2xl border border-white/[0.08] bg-[#141414]/90 backdrop-blur-xl">
                <div className="flex items-center gap-2 mb-3">
                    <div className="w-7 h-7 rounded-lg bg-orange-500/15 flex items-center justify-center">
                        <Icon className="w-4 h-4 text-orange-400" />
                    </div>
                    <span className="text-sm font-semibold text-white">{card.title}</span>
                </div>
                {card.items && !card.items[0]?.type && (
                    <div className="space-y-2">
                        {card.items.map((item, i) => (
                            <div key={i} className="flex items-center justify-between">
                                <span className="text-xs text-slate-400">{item.split('—')[0]}</span>
                                <span className="text-xs font-semibold text-orange-400">{item.split('—')[1]}</span>
                            </div>
                        ))}
                    </div>
                )}
                {card.items && card.items[0]?.type && (
                    <div className="space-y-2">
                        {card.items.map((item, i) => (
                            <div key={i} className={`text-xs px-2 py-1.5 rounded-md border-l-2 ${item.type === 'warn' ? 'border-l-red-500 bg-red-500/5 text-red-300' : 'border-l-orange-500 bg-orange-500/5 text-orange-300'}`}>
                                {item.text}
                            </div>
                        ))}
                    </div>
                )}
                {card.chart && (
                    <div>
                        <div className="flex items-center justify-between mb-1">
                            <span className="text-xs text-slate-500">Default Probability</span>
                            <span className="text-xs font-bold text-orange-400">3.2%</span>
                        </div>
                        <MiniBarChart />
                    </div>
                )}
                {card.verdict && (
                    <div className="text-center">
                        <div className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-green-500/10 border border-green-500/30 rounded-full mb-2">
                            <CheckCircle2 className="w-3.5 h-3.5 text-green-400" />
                            <span className="text-xs font-bold text-green-400">APPROVED</span>
                        </div>
                        <div className="text-2xl font-bold text-white">82<span className="text-sm text-slate-400">/100</span></div>
                        <div className="text-[10px] text-slate-500 mt-0.5">Credit Score — Grade A</div>
                    </div>
                )}
            </div>
        </motion.div>
    )
}


export default function Landing() {
    return (
        <div className="relative overflow-hidden">

            {/* ── SECTION 1: Hero ──────────────────────────────────────────── */}
            <section className="relative min-h-[calc(100vh-64px)] flex flex-col items-center justify-center px-6 pt-8 pb-16">
                {/* Dramatic orange glow background */}
                <div className="absolute inset-0 overflow-hidden pointer-events-none">
                    <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[900px] h-[500px] bg-orange-600/10 rounded-full blur-[180px]" />
                    <div className="absolute top-1/4 right-0 w-[400px] h-[400px] bg-red-600/8 rounded-full blur-[150px]" />
                    <div className="absolute top-1/4 left-0 w-[300px] h-[300px] bg-orange-600/5 rounded-full blur-[120px]" />
                </div>

                <motion.div className="relative z-10 max-w-6xl mx-auto w-full" variants={containerVariants} initial="hidden" animate="show">
                    <div className="text-center mb-8">
                        <motion.div variants={itemVariants} className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-orange-500/10 border border-orange-500/20 mb-8">
                            <span className="flex h-2 w-2 rounded-full bg-orange-500 animate-pulse" />
                            <span className="text-xs font-medium text-orange-300 tracking-wide">18 AI Agents · Zero Bias · Full Transparency</span>
                        </motion.div>

                        <motion.h1 variants={itemVariants} className="text-5xl sm:text-6xl md:text-7xl lg:text-[5.5rem] font-bold tracking-tight leading-[1.08] mb-6">
                            <span className="text-white">Step Into The Future Of</span>
                            <br />
                            <span className="gradient-text">Credit Decisioning.</span>
                        </motion.h1>

                        <motion.p variants={itemVariants} className="text-lg md:text-xl text-slate-400 max-w-2xl mx-auto mb-10 leading-relaxed">
                            AI-optimized credit analysis with 18 adversarial agents —
                            automate underwriting and score SMEs with human-grade decision-making.
                        </motion.p>

                        <motion.div variants={itemVariants} className="flex flex-col sm:flex-row items-center justify-center gap-4">
                            <Link to="/dashboard" className="px-8 py-3.5 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-400 hover:to-red-400 text-white rounded-full font-semibold transition-all shadow-glow-sm hover:shadow-glow flex items-center gap-2 group">
                                Get Started
                                <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                            </Link>
                            <Link to="/about" className="px-8 py-3.5 text-slate-300 hover:text-white font-medium transition-colors flex items-center gap-2">
                                <div className="w-8 h-8 rounded-full border border-slate-600 flex items-center justify-center">
                                    <div className="w-0 h-0 border-t-[5px] border-t-transparent border-b-[5px] border-b-transparent border-l-[8px] border-l-slate-300 ml-0.5" />
                                </div>
                                See it in Action
                            </Link>
                        </motion.div>
                    </div>

                    {/* Orb + Floating Cards */}
                    <motion.div variants={itemVariants} className="relative max-w-4xl mx-auto mt-8" style={{ height: '520px' }}>
                        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 z-10">
                            <div className="orb-container">
                                <div className="orb" /> <div className="orb-glow" />
                                <div className="orb-ring orb-ring-1" /> <div className="orb-ring orb-ring-2" /> <div className="orb-ring orb-ring-3" />
                            </div>
                        </div>
                        <svg className="absolute inset-0 w-full h-full z-[11] pointer-events-none opacity-30" viewBox="0 0 800 520">
                            <line x1="400" y1="260" x2="140" y2="100" stroke="url(#lg)" strokeWidth="1" />
                            <line x1="400" y1="260" x2="660" y2="100" stroke="url(#lg)" strokeWidth="1" />
                            <line x1="400" y1="260" x2="130" y2="400" stroke="url(#lg)" strokeWidth="1" />
                            <line x1="400" y1="260" x2="660" y2="380" stroke="url(#lg)" strokeWidth="1" />
                            <defs><linearGradient id="lg" x1="0%" y1="0%" x2="100%"><stop offset="0%" stopColor="#FF6B35" stopOpacity="0" /><stop offset="50%" stopColor="#FF6B35" stopOpacity="0.5" /><stop offset="100%" stopColor="#FF6B35" stopOpacity="0" /></linearGradient></defs>
                        </svg>
                        {FLOATING_CARDS.map((card, i) => <FloatingCard key={i} card={card} />)}
                    </motion.div>
                </motion.div>
            </section>

            {/* ── SECTION 2: Stats Strip ───────────────────────────────────── */}
            <section className="relative border-y border-white/[0.04]">
                <div className="absolute inset-0 bg-gradient-to-r from-orange-950/20 via-[#080808] to-red-950/20 pointer-events-none" />
                <div className="max-w-6xl mx-auto px-6 py-10 relative z-10">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                        {STATS.map((stat, i) => (
                            <motion.div key={i} initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.1 }}
                                className="group flex items-center gap-4 p-4 rounded-2xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] hover:bg-white/[0.04] transition-all duration-300">
                                <div className={`w-14 h-14 rounded-2xl bg-gradient-to-br ${stat.gradient} flex items-center justify-center flex-shrink-0 shadow-lg group-hover:scale-110 transition-transform duration-300`}>
                                    <stat.icon className="w-6 h-6 text-white" />
                                </div>
                                <div>
                                    <div className="text-3xl font-bold text-white tracking-tight">{stat.value}</div>
                                    <div className="text-xs text-slate-500 uppercase tracking-wider font-medium">{stat.label}</div>
                                </div>
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* ── SECTION 3: Features Grid ─────────────────────────────────── */}
            <section className="relative py-28 px-6">
                <div className="absolute inset-0 overflow-hidden pointer-events-none">
                    <div className="absolute top-1/2 left-1/4 w-[500px] h-[500px] bg-orange-600/5 rounded-full blur-[150px]" />
                    <div className="absolute bottom-0 right-1/4 w-[400px] h-[400px] bg-red-600/5 rounded-full blur-[140px]" />
                </div>
                <div className="max-w-6xl mx-auto relative z-10">
                    <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} className="text-center mb-16">
                        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-orange-500/10 border border-orange-500/20 mb-6">
                            <Sparkles className="w-3.5 h-3.5 text-orange-400" /> <span className="text-xs font-medium text-orange-300">Powered by AI</span>
                        </div>
                        <h2 className="text-3xl md:text-5xl font-bold text-white mb-5 tracking-tight">
                            Powerful Features<br />
                            <span className="bg-gradient-to-r from-orange-400 via-red-400 to-violet-400 bg-clip-text text-transparent">For Smarter Credit Analysis.</span>
                        </h2>
                        <p className="text-lg text-slate-400 max-w-2xl mx-auto">Every dimension of creditworthiness — evaluated by specialized agents with deep domain expertise.</p>
                    </motion.div>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                        {FEATURES.map((f, i) => (
                            <motion.div key={i} initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.08 }}
                                className={`group relative rounded-2xl border border-white/[0.06] bg-white/[0.02] p-6 transition-all duration-300 cursor-default ${f.borderGlow}`}>
                                <div className={`absolute inset-0 rounded-2xl bg-gradient-to-b ${f.gradient} opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none`} />
                                <div className="relative z-10">
                                    <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${f.iconGradient} flex items-center justify-center mb-4 shadow-lg`}><f.icon className="w-6 h-6 text-white" /></div>
                                    <h3 className="text-lg font-semibold text-white mb-2">{f.title}</h3>
                                    <p className="text-sm text-slate-400 leading-relaxed">{f.desc}</p>
                                </div>
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* ── SECTION 4: Pipeline ──────────────────────────────────────── */}
            <section className="relative py-24 px-6">
                <div className="absolute inset-0 overflow-hidden pointer-events-none">
                    <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-[800px] h-[400px] bg-orange-600/5 rounded-full blur-[150px]" />
                </div>
                <div className="max-w-6xl mx-auto relative z-10">
                    <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} className="text-center mb-16">
                        <h2 className="text-3xl md:text-5xl font-bold text-white mb-5 tracking-tight">
                            From documents to decision<br />
                            <span className="bg-gradient-to-r from-orange-400 via-red-400 to-amber-400 bg-clip-text text-transparent">in 5 intelligent steps.</span>
                        </h2>
                        <p className="text-lg text-slate-400 max-w-2xl mx-auto">Our agentic pipeline processes every application through rigorous, multi-layered analysis.</p>
                    </motion.div>
                    <div className="grid grid-cols-1 sm:grid-cols-5 gap-4">
                        {PIPELINE.map((s, i) => (
                            <motion.div key={i} initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: i * 0.12, type: "spring", stiffness: 200 }} className="relative group">
                                <div className={`relative rounded-2xl border ${s.border} ${s.bg} p-5 text-center h-full flex flex-col items-center transition-all duration-300 hover:border-opacity-60`}>
                                    <div className="absolute inset-0 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none" style={{ boxShadow: `0 0 40px ${s.glow}, inset 0 0 40px ${s.glow}` }} />
                                    <div className={`absolute -top-3 left-1/2 -translate-x-1/2 w-7 h-7 rounded-full bg-gradient-to-br ${s.gradient} text-white text-xs font-bold flex items-center justify-center shadow-lg border-2 border-[#080808]`}>{i + 1}</div>
                                    <div className={`w-12 h-12 rounded-xl ${s.bg} border ${s.border} flex items-center justify-center mb-3 mt-2 group-hover:scale-110 transition-transform duration-300`}>
                                        <s.icon className={`w-6 h-6 ${s.iconColor}`} />
                                    </div>
                                    <h4 className="text-sm font-bold text-white mb-1">{s.title}</h4>
                                    <p className="text-xs text-slate-500 leading-relaxed">{s.desc}</p>
                                </div>
                                {i < PIPELINE.length - 1 && <div className="hidden sm:flex absolute top-1/2 -right-3 z-10 items-center"><div className={`w-2 h-2 rounded-full bg-gradient-to-r ${s.gradient}`} /></div>}
                            </motion.div>
                        ))}
                    </div>
                </div>
            </section>

            {/* ── SECTION 5: CTA Footer ────────────────────────────────────── */}
            <section className="relative py-24 px-6 overflow-hidden">
                <div className="absolute inset-0 pointer-events-none">
                    <div className="absolute inset-0 bg-gradient-to-b from-transparent via-orange-950/20 to-orange-950/30" />
                    <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-[600px] h-[300px] bg-orange-500/10 rounded-full blur-[120px]" />
                </div>
                <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} className="max-w-3xl mx-auto relative z-10">
                    <div className="text-center p-12 rounded-3xl border border-white/[0.06] bg-white/[0.02] backdrop-blur-sm relative overflow-hidden">
                        <div className="absolute top-0 inset-x-0 h-px bg-gradient-to-r from-transparent via-orange-500/50 to-transparent" />
                        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-orange-500/10 border border-orange-500/20 mb-6">
                            <Sparkles className="w-3.5 h-3.5 text-orange-400" /><span className="text-xs font-medium text-orange-300">Free to try</span>
                        </div>
                        <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">Ready to automate credit analysis?</h2>
                        <p className="text-slate-400 mb-8 text-lg max-w-lg mx-auto">Upload your first document and let 18 AI agents do the work in under 2 minutes.</p>
                        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                            <Link to="/dashboard" className="px-10 py-4 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-400 hover:to-red-400 text-white rounded-full font-semibold transition-all shadow-glow-sm hover:shadow-glow group text-lg flex items-center gap-2">
                                Start Free Analysis <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
                            </Link>
                            <Link to="/about" className="px-8 py-4 text-slate-400 hover:text-white border border-white/10 hover:border-white/20 rounded-full font-medium transition-all">View Architecture</Link>
                        </div>
                    </div>
                </motion.div>
            </section>
        </div>
    )
}
