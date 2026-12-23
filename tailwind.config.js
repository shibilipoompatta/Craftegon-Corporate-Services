/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./index.html",
    "./*.html",
    "./business-setup/**/*.html",
    "./gst-advisory/**/*.html",
    "./corporate-governance/**/*.html",
    "./direct-tax/**/*.html",
    "./brand-protection/**/*.html",
    "./workforce-digital/**/*.html",
    "./knowledge/**/*.html",
    "./about/**/*.html",
    "./privacy/**/*.html",
    "./terms/**/*.html",
    "./data-policy/**/*.html",
    "./assets/js/**/*.js",
    "./build_*.py",
    "./shared_chrome.py",
    "!./docs/**",
    "!./node_modules/**",
    "!./extracted_content/**"
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Manrope', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        display: ['Cinzel', 'Georgia', 'Times New Roman', 'serif'],
        mono: ['DM Mono', 'ui-monospace', 'SFMono-Regular', 'Consolas', 'monospace'],
      },
      colors: {
        void: 'rgb(var(--bg-void-rgb) / <alpha-value>)',
        surface: 'rgb(var(--bg-surface-rgb) / <alpha-value>)',
        elevated: 'rgb(var(--bg-elevated-rgb) / <alpha-value>)',
        hairline: 'var(--border-hairline)',
        control: 'rgb(var(--border-control-rgb) / <alpha-value>)',
        ink: {
          DEFAULT: 'rgb(var(--ink-primary-rgb) / <alpha-value>)',
          primary: 'rgb(var(--ink-primary-rgb) / <alpha-value>)',
          secondary: 'rgb(var(--ink-secondary-rgb) / <alpha-value>)',
          muted: 'rgb(var(--ink-muted-rgb) / <alpha-value>)',
          error: 'rgb(var(--ink-error-rgb) / <alpha-value>)',
        },
        ice: {
          DEFAULT: 'rgb(var(--accent-ice-rgb) / <alpha-value>)',
          soft: 'rgb(var(--accent-ice-soft-rgb) / <alpha-value>)',
        },
        brass: {
          DEFAULT: 'rgb(var(--accent-brass-rgb) / <alpha-value>)',
          soft: 'rgb(var(--accent-brass-soft-rgb) / <alpha-value>)',
        },
        cta: {
          bg: 'rgb(var(--btn-primary-bg-rgb) / <alpha-value>)',
          ink: 'rgb(var(--btn-primary-ink-rgb) / <alpha-value>)',
        },
        live: {
          dot: 'rgb(var(--status-live-dot-rgb) / <alpha-value>)',
          ink: 'rgb(var(--status-live-ink-rgb) / <alpha-value>)',
        },
        brand: {
          white: 'rgb(var(--bg-surface-rgb) / <alpha-value>)',
          sky: 'rgb(var(--accent-ice-rgb) / <alpha-value>)',
          skyHover: 'rgb(var(--btn-primary-bg-rgb) / <alpha-value>)',
          skyLight: 'rgb(var(--accent-ice-soft-rgb) / <alpha-value>)',
          slate: 'rgb(var(--ink-secondary-rgb) / <alpha-value>)',
          silver: 'rgb(var(--ink-muted-rgb) / <alpha-value>)',
          gold: 'rgb(var(--accent-brass-rgb) / <alpha-value>)',
          goldLight: 'rgb(var(--accent-brass-soft-rgb) / <alpha-value>)',
          dark: 'rgb(var(--ink-primary-rgb) / <alpha-value>)',
          darkAlt: 'rgb(var(--bg-elevated-rgb) / <alpha-value>)',
        }
      },
      boxShadow: {
        telemetry: '0 24px 64px -20px rgb(0 0 0 / 0.55)',
        focusIce: '0 0 0 3px rgb(var(--accent-ice-rgb) / 0.35)',
      }
    },
  },
  plugins: [],
};
