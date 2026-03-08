import { Link, useLocation } from 'react-router-dom'

export default function Navbar() {
    const loc = useLocation()

    const navLink = (path, label) => {
        const active = loc.pathname === path
        return (
            <Link
                to={path}
                className={`px-3 py-2 rounded-md transition-colors ${active ? 'text-primary font-medium bg-primary/10' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'}`}
            >
                {label}
            </Link>
        )
    }

    return (
        <nav className="h-16 border-b border-border bg-background/80 backdrop-blur-md sticky top-0 z-50 flex items-center justify-between px-6">
            <div className="flex items-center gap-2">
                <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center font-bold text-white shadow-glow-sm">
                    IC
                </div>
                <span className="font-semibold text-lg tracking-tight">Intelli-Credit</span>
            </div>
            <div className="flex gap-2">
                {navLink('/', 'Home')}
                {navLink('/dashboard', 'Dashboard')}
                {navLink('/about', 'Architecture')}
            </div>
        </nav>
    )
}
