import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import App from './App.jsx'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <BrowserRouter>
            <App />
            <Toaster
                position="bottom-right"
                toastOptions={{
                    style: {
                        background: '#0f1629',
                        color: '#e2e8f0',
                        border: '1px solid rgba(255,255,255,0.08)',
                    },
                    success: { iconTheme: { primary: '#22c55e', secondary: '#0f1629' } },
                    error: { iconTheme: { primary: '#ef4444', secondary: '#0f1629' } },
                }}
            />
        </BrowserRouter>
    </React.StrictMode>,
)
