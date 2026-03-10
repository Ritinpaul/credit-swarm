import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import App from './App'
import './index.css'

createRoot(document.getElementById('root')).render(
    <StrictMode>
        <BrowserRouter>
            <App />
            <Toaster
                position="bottom-right"
                toastOptions={{
                    style: {
                        background: '#1A1A1A',
                        color: '#f8fafc',
                        borderRadius: '12px',
                        border: '1px solid rgba(255,255,255,0.06)',
                    },
                    iconTheme: {
                        primary: '#FF6B35',
                        secondary: '#1A1A1A',
                    },
                }}
            />
        </BrowserRouter>
    </StrictMode>
)
