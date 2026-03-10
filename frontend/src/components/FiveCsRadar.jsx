import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer, Tooltip } from 'recharts'

const CustomTooltip = ({ active, payload }) => {
    if (active && payload?.[0]) {
        const { name, score } = payload[0].payload
        return (
            <div className="glass px-3 py-2 rounded-lg text-sm">
                <p className="font-medium text-white">{name}</p>
                <p className="text-orange-400">{score}/100</p>
            </div>
        )
    }
    return null
}

export default function FiveCsRadar({ scores }) {
    if (!scores) return null

    const data = [
        { name: 'Character', score: scores.character ?? 0, fullMark: 100 },
        { name: 'Capacity', score: scores.capacity ?? 0, fullMark: 100 },
        { name: 'Capital', score: scores.capital ?? 0, fullMark: 100 },
        { name: 'Collateral', score: scores.collateral ?? 0, fullMark: 100 },
        { name: 'Conditions', score: scores.conditions ?? 0, fullMark: 100 },
    ]

    return (
        <div className="glass p-6 rounded-xl">
            <h3 className="text-lg font-semibold mb-4 gradient-text-blue">Five Cs Assessment</h3>
            <div className="w-full h-64">
                <ResponsiveContainer width="100%" height="100%">
                    <RadarChart cx="50%" cy="50%" outerRadius="75%" data={data}>
                        <PolarGrid stroke="rgba(255,107,53,0.12)" />
                        <PolarAngleAxis
                            dataKey="name"
                            tick={{ fill: '#94a3b8', fontSize: 12 }}
                        />
                        <PolarRadiusAxis
                            angle={90}
                            domain={[0, 100]}
                            tick={{ fill: '#64748b', fontSize: 10 }}
                            tickCount={5}
                        />
                        <Tooltip content={<CustomTooltip />} />
                        <Radar
                            name="Score"
                            dataKey="score"
                            stroke="#FF6B35"
                            fill="#FF6B35"
                            fillOpacity={0.25}
                            strokeWidth={2}
                            animationDuration={1200}
                            animationEasing="ease-out"
                        />
                    </RadarChart>
                </ResponsiveContainer>
            </div>
            {/* Score pills */}
            <div className="flex flex-wrap gap-2 mt-3 justify-center">
                {data.map((d) => (
                    <span
                        key={d.name}
                        className="px-2.5 py-1 text-xs rounded-full bg-[#1A1A1A] border border-white/[0.06] text-slate-300"
                    >
                        {d.name}: <span className="text-orange-400 font-medium">{d.score}</span>
                    </span>
                ))}
            </div>
        </div>
    )
}
