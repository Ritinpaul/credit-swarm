import { Link, useLocation } from 'react-router-dom'

export default function Navbar() {
    const loc = useLocation()

    const navLink = (path, label) => {
        const active = loc.pathname === path
        return (
            <Link
                to={path}
                className={`px-4 py-1.5 rounded-full text-sm transition-all duration-200 ${active
                    ? 'text-white font-medium bg-primary/90 shadow-glow-sm'
                    : 'text-slate-400 hover:text-white'
                    }`}
            >
                {label}
            </Link>
        )
    }

    return (
        <nav className="h-16 border-b border-white/[0.06] bg-[#080808]/90 backdrop-blur-md sticky top-0 z-50 flex items-center justify-between px-6">
            <div className="flex items-center gap-2.5">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-orange-500 to-red-600 flex items-center justify-center shadow-glow-sm">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M12 2L2 7l10 5 10-5-10-5Z" />
                        <path d="m2 17 10 5 10-5" />
                        <path d="m2 12 10 5 10-5" />
                    </svg>
                </div>
                <span className="font-semibold text-lg tracking-tight text-white">Credit-Swarm</span>
            </div>

            <div className="hidden sm:flex items-center gap-1 bg-white/[0.03] border border-white/[0.06] rounded-full px-1.5 py-1">
                {navLink('/', 'Home')}
                {navLink('/dashboard', 'Dashboard')}
                {navLink('/about', 'Architecture')}
            </div>

            <Link
                to="/dashboard"
                className="px-5 py-2 bg-gradient-to-r from-orange-500 to-red-500 hover:from-orange-400 hover:to-red-400 text-white text-sm font-semibold rounded-full transition-all shadow-glow-sm hover:shadow-glow flex items-center gap-1.5"
            >
                Get Started
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M5 12h14" /><path d="m12 5 7 7-7 7" /></svg>
            </Link>
        </nav>
    )
}
