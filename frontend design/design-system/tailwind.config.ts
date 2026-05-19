import type { Config } from "tailwindcss";

/**
 * Acufy design tokens for Tailwind.
 *
 * All colors resolve to CSS variables defined in globals.css, so light/dark
 * theme switching works without rebuilding Tailwind.
 *
 * ⚠ Update the `content` globs to match the target project's source paths
 * before running build.
 */
const config: Config = {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg:            "var(--bg)",
        "bg-2":        "var(--bg-2)",
        card:          "var(--bg-card)",
        elevated:      "var(--bg-elevated)",
        glass:         "var(--bg-glass)",

        line:          "var(--line)",
        "line-warm":   "var(--line-warm)",
        "line-strong": "var(--line-strong)",

        text:          "var(--text)",
        muted:         "var(--text-muted)",
        dim:           "var(--text-dim)",

        gold:          "var(--gold)",
        "gold-light":  "var(--gold-light)",
        "gold-dark":   "var(--gold-dark)",
        "gold-glow":   "var(--gold-glow)",

        green:         "var(--green)",
        "green-light": "var(--green-light)",
        red:           "var(--red)",
        "red-light":   "var(--red-light)",
        blue:          "var(--blue)",
        "blue-light":  "var(--blue-light)",
        orange:        "var(--orange)",
        "orange-light":"var(--orange-light)",
      },

      fontFamily: {
        display: ["var(--font-display)", "Georgia", "serif"],
        body:    ["var(--font-body)", "system-ui", "sans-serif"],
        mono:    ["var(--font-mono)", "Courier New", "monospace"],
      },

      fontSize: {
        display:  ["clamp(48px, 9vw, 96px)",   { lineHeight: "1.0",  letterSpacing: "-0.02em" }],
        h1:       ["clamp(36px, 5vw, 56px)",   { lineHeight: "1.1",  letterSpacing: "-0.015em" }],
        h2:       ["clamp(26px, 3.5vw, 40px)", { lineHeight: "1.2",  letterSpacing: "-0.01em" }],
        h3:       ["clamp(20px, 2.4vw, 28px)", { lineHeight: "1.3" }],
        body:     ["15px",  { lineHeight: "1.7" }],
        "body-sm":["14px",  { lineHeight: "1.65" }],
        caption:  ["12px",  { lineHeight: "1.5",  fontWeight: "500" }],
        label:    ["11px",  { lineHeight: "1",    letterSpacing: "0.12em", fontWeight: "500" }],
        "mono-sm":["12px",  { lineHeight: "1.5",  fontWeight: "500" }],
        mono:     ["13px",  { lineHeight: "1.5",  letterSpacing: "0.02em", fontWeight: "500" }],
      },

      borderRadius: {
        sm:   "var(--r-sm)",
        md:   "var(--r-md)",
        lg:   "var(--r-lg)",
        xl:   "var(--r-xl)",
        full: "var(--r-full)",
      },

      boxShadow: {
        card:  "var(--shadow-card)",
        float: "var(--shadow-float)",
        gold:  "var(--shadow-gold)",
        inset: "var(--shadow-inset)",
      },

      transitionTimingFunction: {
        smooth: "cubic-bezier(0.4, 0, 0.2, 1)",
      },

      transitionDuration: {
        fast: "150ms",
        base: "300ms",
        slow: "600ms",
      },

      backdropBlur: {
        xl: "24px",
      },

      backgroundImage: {
        "gold-gradient":
          "linear-gradient(135deg, var(--gold-light) 0%, var(--gold) 60%, #a07028 100%)",
        "radial-gold":
          "radial-gradient(ellipse 60% 50% at 50% 50%, var(--gold-glow) 0%, transparent 70%)",
      },

      maxWidth: {
        page: "1440px",
      },
    },
  },
  plugins: [],
};

export default config;
