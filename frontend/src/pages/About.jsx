export default function About() {
    return (
        <div className="p-8">
            <h2 className="text-3xl font-semibold mb-6">Architecture</h2>
            <div className="glass p-6 rounded-xl">
                <p className="text-slate-400 mb-4">
                    Intelli-Credit utilizes a 16-agent Constitutional Multi-Agent architecture across 5 layers.
                </p>
                <ul className="list-disc pl-6 space-y-2 text-slate-300">
                    <li>Five Cs Analysis Layer (5 agents)</li>
                    <li>Research Swarm (3 agents)</li>
                    <li>Specialist Intelligence (4 agents)</li>
                    <li>Decision Committee (3 agents)</li>
                    <li>Meta / Orchestration (1 agent)</li>
                </ul>
            </div>
        </div>
    )
}
