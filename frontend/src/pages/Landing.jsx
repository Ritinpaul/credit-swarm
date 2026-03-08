export default function Landing() {
    return (
        <div className="flex flex-col items-center justify-center min-h-[calc(100vh-64px)] p-8">
            <h1 className="text-5xl font-bold gradient-text mb-6">The AI Credit Brain</h1>
            <p className="text-xl text-slate-400 mb-8 text-center max-w-2xl">
                16 Agents. Zero Bias. Full Transparency.
            </p>
            <a href="/dashboard" className="px-6 py-3 bg-primary hover:bg-primary-light text-white rounded-lg font-medium transition-colors">
                Try Live Demo
            </a>
        </div>
    )
}
