import UploadCard from '../components/UploadCard'
import DemoScenarios from '../components/DemoScenarios'
import { Brain, Shield, Search, BarChart3, Scale } from 'lucide-react'

const FEATURES = [
    { icon: Brain, label: 'Five Cs Analysis', desc: 'Character, Capacity, Capital, Collateral, Conditions' },
    { icon: Search, label: 'Research Swarm', desc: 'Optimist + Pessimist + Fact-Checker debate' },
    { icon: Shield, label: 'Specialist Intelligence', desc: 'ESG, AML/KYC, Forensic, Sector Stress' },
    { icon: BarChart3, label: 'ML Scoring Engine', desc: 'XGBoost + LightGBM ensemble with SHAP' },
    { icon: Scale, label: 'Decision Committee', desc: 'Prosecutor → Defense → Judge → Bias Audit' },
]

export default function Dashboard() {
    return (
        <div className="p-8 max-w-5xl mx-auto">
            {/* Hero */}
            <div className="text-center mb-10">
                <h2 className="text-3xl font-bold gradient-text mb-3">Credit Analysis Dashboard</h2>
                <p className="text-slate-400 max-w-lg mx-auto">
                    Upload company financials and let 16 AI agents assess creditworthiness in minutes.
                </p>
            </div>

            {/* Upload Card */}
            <UploadCard />

            {/* Demo Scenarios Section */}
            <DemoScenarios />

            {/* Features Grid */}
            <div className="mt-12">
                <h3 className="text-lg font-semibold text-slate-300 mb-4 text-center">Pipeline Stages</h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
                    {FEATURES.map((f) => (
                        <div
                            key={f.label}
                            className="glass glass-hover p-4 rounded-xl flex flex-col items-center text-center gap-2"
                        >
                            <f.icon className="w-6 h-6 text-primary" />
                            <p className="text-sm font-medium text-slate-200">{f.label}</p>
                            <p className="text-xs text-slate-500 leading-snug">{f.desc}</p>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
}
