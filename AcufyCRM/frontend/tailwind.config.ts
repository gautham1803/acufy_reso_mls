import type { Config } from 'tailwindcss'
import plugin from 'tailwindcss/plugin'

const config: Config = {
  darkMode: ['class'],
  content: [
    './index.html',
    './src/**/*.{ts,tsx,js,jsx}',
  ],
  theme: {
    extend: {
      colors: {
        // ── Dynamic theme via CSS variables ───────────────────────────────
        bg: {
          primary:   'rgb(var(--bg-primary)   / <alpha-value>)',
          secondary: 'rgb(var(--bg-secondary) / <alpha-value>)',
          tertiary:  'rgb(var(--bg-tertiary)  / <alpha-value>)',
        },
        accent: {
          primary: 'rgb(var(--accent-primary) / <alpha-value>)',
          success: 'rgb(var(--accent-success) / <alpha-value>)',
          warning: 'rgb(var(--accent-warning) / <alpha-value>)',
          danger:  'rgb(var(--accent-danger)  / <alpha-value>)',
          ai:      'rgb(var(--accent-ai)      / <alpha-value>)',
        },
        text: {
          primary:   'rgb(var(--text-primary)   / <alpha-value>)',
          secondary: 'rgb(var(--text-secondary) / <alpha-value>)',
          muted:     'rgb(var(--text-muted)     / <alpha-value>)',
        },
        // ── AcufyHomes brand palette (static) ────────────────────────────
        navy: {
          DEFAULT: '#1E305C',
          dark:    '#152444',
          light:   '#EEF1F7',
        },
        cream: {
          DEFAULT: '#F5F1EC',
          light:   '#FAF8F3',
          dark:    '#E8E0CE',
        },
        taupe: {
          DEFAULT: '#A68B5B',
          light:   '#C4A980',
        },
        // ── RE pipeline stages ────────────────────────────────────────────
        stage: {
          new:         '#64748b',
          qualifying:  '#f59e0b',
          qualified:   '#3b82f6',
          proposal:    '#8b5cf6',
          negotiation: '#ec4899',
          won:         '#10b981',
          lost:        '#ef4444',
        },
      },
      fontFamily: {
        display: ['"Plus Jakarta Sans"', 'sans-serif'],
        body:    ['"Plus Jakarta Sans"', 'sans-serif'],
        mono:    ['"JetBrains Mono"', 'monospace'],
      },
      borderRadius: {
        sm:  '6px',
        md:  '10px',
        lg:  '14px',
        xl:  '20px',
      },
      boxShadow: {
        'ai-glow':   '0 0 24px rgba(166,139,91,0.18)',
        'ai-active': '0 0 40px rgba(166,139,91,0.30)',
        card:        '0 1px 3px rgba(30,48,92,.04), 0 4px 12px rgba(30,48,92,.05)',
        'card-hover':'0 4px 20px rgba(30,48,92,.10), 0 10px 30px rgba(30,48,92,.07)',
        elevation:   '0 4px 16px rgba(30,48,92,.10)',
        modal:       '0 20px 60px rgba(30,48,92,.14)',
        nav:         '0 2px 8px rgba(30,48,92,.08)',
      },
      animation: {
        'pulse-ai': 'pulse-ai 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'thinking': 'thinking 1.4s ease-in-out infinite',
        'fade-in':  'fadeIn 0.2s ease-in-out',
        'slide-in': 'slideIn 0.2s ease-out',
      },
      keyframes: {
        'pulse-ai': {
          '0%, 100%': { opacity: '1' },
          '50%':      { opacity: '0.5' },
        },
        'thinking': {
          '0%, 60%, 100%': { opacity: '0.3' },
          '30%':           { opacity: '1' },
        },
        fadeIn: {
          '0%':   { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideIn: {
          '0%':   { transform: 'translateY(-8px)', opacity: '0' },
          '100%': { transform: 'translateY(0)',    opacity: '1' },
        },
      },
    },
  },
  plugins: [
    plugin(function ({ addUtilities }) {
      addUtilities({
        '.text-truncate': {
          overflow: 'hidden',
          textOverflow: 'ellipsis',
          whiteSpace: 'nowrap',
        },
        '.line-clamp-2': {
          display: '-webkit-box',
          WebkitLineClamp: '2',
          WebkitBoxOrient: 'vertical',
          overflow: 'hidden',
        },
        '.scrollbar-hide': {
          scrollbarWidth: 'none',
          '&::-webkit-scrollbar': { display: 'none' },
        },
      })
    }),
  ],
}

export default config
