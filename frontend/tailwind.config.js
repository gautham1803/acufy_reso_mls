/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // ─────────────────────────────────────────────────────────────
        // Existing Acufy Homes palette — KEEP for backwards-compat.
        // ─────────────────────────────────────────────────────────────
        blue: {
          50:  '#EEF1F7',
          100: '#D4DBEE',
          200: '#A9B7DD',
          300: '#7E93CB',
          400: '#536FBA',
          500: '#2D4FA0',
          600: '#1E305C',
          700: '#152444',
          800: '#0E1830',
          900: '#070D1C',
          // Acufy semantic adds — merged via Tailwind extend
          DEFAULT: 'var(--blue)',
          light:   'var(--blue-light)',
        },
        brand: {
          DEFAULT: '#1E305C',
          dark:    '#152444',
          light:   '#EEF1F7',
          cream:   '#F4EFE4',
          sage:    '#B4C2AC',
          taupe:   '#A68B5B',
        },
        cream: { DEFAULT: '#F4EFE4', light: '#FAF8F3', dark: '#E8E0CE' },
        sage:  { DEFAULT: '#B4C2AC', light: '#D6DFCF', dark: '#8A9E83' },
        taupe: { DEFAULT: '#A68B5B', light: '#C4A980', dark: '#7A6138' },

        // ─────────────────────────────────────────────────────────────
        // Acufy design tokens — drive light/dark theme via CSS vars.
        // Defined in src/index.css :root[data-theme="..."].
        // ─────────────────────────────────────────────────────────────
        bg:            'var(--bg)',
        'bg-2':        'var(--bg-2)',
        card:          'var(--bg-card)',
        elevated:      'var(--bg-elevated)',
        glass:         'var(--bg-glass)',

        line:          'var(--line)',
        'line-warm':   'var(--line-warm)',
        'line-strong': 'var(--line-strong)',

        text:          'var(--text)',
        muted:         'var(--text-muted)',
        dim:           'var(--text-dim)',

        gold:          'var(--gold)',
        'gold-light':  'var(--gold-light)',
        'gold-dark':   'var(--gold-dark)',
        'gold-glow':   'var(--gold-glow)',

        // Semantic-tone keys merged into Tailwind defaults via extend.
        // `bg-green` resolves to DEFAULT (Acufy var); `bg-green-500` still
        // works (Tailwind default palette). Same for red / orange.
        green:  { DEFAULT: 'var(--green)',  light: 'var(--green-light)' },
        red:    { DEFAULT: 'var(--red)',    light: 'var(--red-light)' },
        orange: { DEFAULT: 'var(--orange)', light: 'var(--orange-light)' },
      },
      fontFamily: {
        // Existing target font — keep so legacy markup unchanged
        sans:    ['Plus Jakarta Sans', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'sans-serif'],
        // Acufy typography
        display: ['var(--font-display)', 'Georgia', 'serif'],
        body:    ['var(--font-body)', 'system-ui', 'sans-serif'],
        mono:    ['var(--font-mono)', 'Courier New', 'monospace'],
      },
      fontSize: {
        display:  ['clamp(48px, 9vw, 96px)',   { lineHeight: '1.0',  letterSpacing: '-0.02em' }],
        h1:       ['clamp(36px, 5vw, 56px)',   { lineHeight: '1.1',  letterSpacing: '-0.015em' }],
        h2:       ['clamp(26px, 3.5vw, 40px)', { lineHeight: '1.2',  letterSpacing: '-0.01em' }],
        h3:       ['clamp(20px, 2.4vw, 28px)', { lineHeight: '1.3' }],
        body:     ['15px',  { lineHeight: '1.7' }],
        'body-sm':['14px',  { lineHeight: '1.65' }],
        caption:  ['12px',  { lineHeight: '1.5',  fontWeight: '500' }],
        label:    ['11px',  { lineHeight: '1',    letterSpacing: '0.12em', fontWeight: '500' }],
        'mono-sm':['12px',  { lineHeight: '1.5',  fontWeight: '500' }],
        mono:     ['13px',  { lineHeight: '1.5',  letterSpacing: '0.02em', fontWeight: '500' }],
      },
      boxShadow: {
        // Existing target shadows
        card:        '0 1px 4px rgba(0,0,0,.08), 0 4px 12px rgba(0,0,0,.06)',
        'card-hover':'0 4px 16px rgba(0,0,0,.12), 0 8px 24px rgba(0,0,0,.08)',
        nav:         '0 2px 8px rgba(0,0,0,.08)',
        modal:       '0 20px 60px rgba(0,0,0,.18)',
        // Acufy
        float:       'var(--shadow-float)',
        gold:        'var(--shadow-gold)',
        inset:       'var(--shadow-inset)',
      },
      borderRadius: {
        xl:  '12px',
        '2xl': '16px',
        '3xl': '20px',
      },
      transitionTimingFunction: {
        smooth: 'cubic-bezier(0.4, 0, 0.2, 1)',
      },
      transitionDuration: {
        fast: '150ms',
        base: '300ms',
        slow: '600ms',
      },
      backdropBlur: { xl: '24px' },
      backgroundImage: {
        'gold-gradient': 'linear-gradient(135deg, var(--gold-light) 0%, var(--gold) 60%, #a07028 100%)',
        'radial-gold':   'radial-gradient(ellipse 60% 50% at 50% 50%, var(--gold-glow) 0%, transparent 70%)',
      },
      maxWidth: { page: '1440px' },
    },
  },
  plugins: [],
}
