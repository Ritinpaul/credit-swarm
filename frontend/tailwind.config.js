/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Dark background
        background: {
          DEFAULT: '#0a0f1e',
          card:    '#0f1629',
          elevated:'#151d35',
        },
        // Brand accent (electric blue)
        primary: {
          DEFAULT: '#3b82f6',
          light:   '#60a5fa',
          dark:    '#1d4ed8',
          glow:    'rgba(59,130,246,0.3)',
        },
        // Verdict colors
        verdict: {
          approve:     '#22c55e',
          reject:      '#ef4444',
          conditional: '#f59e0b',
        },
        // Agent layer colors
        layer: {
          fiveCs:    '#8b5cf6',   // purple
          swarm:     '#06b6d4',   // cyan
          specialist:'#f97316',   // orange
          decision:  '#3b82f6',   // blue
          meta:      '#ec4899',   // pink
        },
        border: {
          DEFAULT: 'rgba(255,255,255,0.08)',
          hover:   'rgba(255,255,255,0.16)',
        },
      },
      fontFamily: {
        sans:  ['Inter', 'system-ui', 'sans-serif'],
        mono:  ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'glass': 'linear-gradient(135deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0.01) 100%)',
      },
      backdropBlur: {
        xs: '2px',
      },
      animation: {
        'pulse-slow':  'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'float':       'float 6s ease-in-out infinite',
        'glow':        'glow 2s ease-in-out infinite alternate',
        'slide-up':    'slideUp 0.4s ease-out',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%':       { transform: 'translateY(-8px)' },
        },
        glow: {
          '0%':   { boxShadow: '0 0 5px rgba(59,130,246,0.4)' },
          '100%': { boxShadow: '0 0 20px rgba(59,130,246,0.8), 0 0 40px rgba(59,130,246,0.3)' },
        },
        slideUp: {
          '0%':   { transform: 'translateY(20px)', opacity: 0 },
          '100%': { transform: 'translateY(0)',    opacity: 1 },
        },
      },
      boxShadow: {
        'card':    '0 4px 24px rgba(0,0,0,0.4)',
        'glow-sm': '0 0 8px rgba(59,130,246,0.4)',
        'glow-md': '0 0 20px rgba(59,130,246,0.6)',
        'glow-approve':     '0 0 20px rgba(34,197,94,0.4)',
        'glow-reject':      '0 0 20px rgba(239,68,68,0.4)',
        'glow-conditional': '0 0 20px rgba(245,158,11,0.4)',
      },
    },
  },
  plugins: [],
}
