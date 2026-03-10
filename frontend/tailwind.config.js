/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        /* ── Deep charcoal black base ──────────────────────────── */
        background: '#080808',

        /* ── Fiery orange accent ───────────────────────────────── */
        primary: '#FF6B35',

        /* ── Semantic verdict colours (unchanged) ──────────────── */
        verdict: {
          approve: '#22c55e',
          reject: '#ef4444',
          conditional: '#f59e0b',
        },

        /* ── Surface layers ────────────────────────────────────── */
        layer: {
          1: '#111111',
          2: '#1A1A1A',
          3: '#222222',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      animation: {
        glow: 'glow 3s ease-in-out infinite alternate',
        shimmer: 'shimmer 2.5s linear infinite',
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 15px rgba(255,107,53,0.4)' },
          '100%': { boxShadow: '0 0 30px rgba(255,107,53,0.7)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
    },
  },
  plugins: [],
}
