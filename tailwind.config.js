/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        background: '#0E1117',
        surface: '#161B22',
        'surface-elevated': '#1C2128',
        border: '#30363D',
        'text-primary': '#E6EDF3',
        'text-secondary': '#8B949E',
        accent: '#58A6FF',
        'accent-hover': '#1F6FEB',
        success: '#3FB950',
        warning: '#D29922',
        error: '#F85149',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      fontSize: {
        xs: '12px',
        sm: '14px',
        base: '16px',
        lg: '20px',
        xl: '24px',
        '2xl': '32px',
      },
      spacing: {
        18: '72px',
        88: '352px',
      },
      boxShadow: {
        subtle: '0 1px 3px rgba(0,0,0,0.12)',
        card: '0 2px 8px rgba(0,0,0,0.2)',
      },
      borderRadius: {
        DEFAULT: '4px',
        lg: '8px',
      },
      keyframes: {
        'pulse-subtle': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.7' },
        },
        'pulse-slow': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.8' },
        },
      },
      animation: {
        'pulse-subtle': 'pulse-subtle 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'pulse-slow': 'pulse-slow 3s ease-in-out infinite',
      },
    },
  },
  plugins: [],
}
