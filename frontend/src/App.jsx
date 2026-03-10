import { Routes, Route, useLocation } from 'react-router-dom'
import { AnimatePresence, motion } from 'framer-motion'
import Landing from './pages/Landing'
import Dashboard from './pages/Dashboard'
import Analysis from './pages/Analysis'
import DemoAnalysis from './pages/DemoAnalysis'
import About from './pages/About'
import Navbar from './components/Navbar'

const pageVariants = {
    initial: { opacity: 0, y: 15 },
    enter: { opacity: 1, y: 0, transition: { duration: 0.4, ease: 'easeOut' } },
    exit: { opacity: 0, y: -15, transition: { duration: 0.3, ease: 'easeIn' } }
}

function PageWrapper({ children }) {
    return (
        <motion.div
            variants={pageVariants}
            initial="initial"
            animate="enter"
            exit="exit"
            className="w-full h-full"
        >
            {children}
        </motion.div>
    )
}

export default function App() {
    const location = useLocation()

    return (
        <div className="min-h-screen bg-background text-slate-200">
            <Navbar />
            <AnimatePresence mode="wait">
                <Routes location={location} key={location.pathname}>
                    <Route path="/" element={<PageWrapper><Landing /></PageWrapper>} />
                    <Route path="/dashboard" element={<PageWrapper><Dashboard /></PageWrapper>} />
                    <Route path="/analysis/:id" element={<PageWrapper><Analysis /></PageWrapper>} />
                    <Route path="/demo/:scenarioKey" element={<PageWrapper><DemoAnalysis /></PageWrapper>} />
                    <Route path="/about" element={<PageWrapper><About /></PageWrapper>} />
                </Routes>
            </AnimatePresence>
        </div>
    )
}
