import { Routes, Route } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import Landing from './pages/Landing'
import Dashboard from './pages/Dashboard'
import Analysis from './pages/Analysis'
import About from './pages/About'
import Navbar from './components/Navbar'

export default function App() {
    return (
        <div className="min-h-screen bg-background text-slate-200">
            <Navbar />
            <AnimatePresence mode="wait">
                <Routes>
                    <Route path="/" element={<Landing />} />
                    <Route path="/dashboard" element={<Dashboard />} />
                    <Route path="/analysis/:id" element={<Analysis />} />
                    <Route path="/about" element={<About />} />
                </Routes>
            </AnimatePresence>
        </div>
    )
}
