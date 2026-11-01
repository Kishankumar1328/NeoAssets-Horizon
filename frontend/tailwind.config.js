/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Flux Exact Color Tokens
        flux: {
          dark: '#202023',       // Primary Dark (Sidebar, Dark Analytics Card, Dark Bubbles)
          darker: '#161618',     // Deepest Dark
          lime: '#D8FF3E',       // Neon Lime Accent (Active Badges, Highlights, Chart Bars)
          limeHover: '#c8f51d',
          lavender: '#B8AEF5',   // Lavender Accent (Bubbles, Dot Matrix, Secondary Bars)
          lavenderLight: '#e9e5fc',
          canvas: '#eef0f4',     // Light Gray Workspace Canvas (#E7E7E7 / #EEF0F4)
          card: '#FFFFFF',       // Pure White Cards
          border: '#E2E4EA',     // Soft Card Borders
          grayText: '#71717A',   // Secondary Gray Text (#A0A0A5 / #71717A)
          textDark: '#202023',   // Primary Dark Text
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      borderRadius: {
        'xl': '14px',
        '2xl': '20px',
        '3xl': '28px',
        '4xl': '36px',
      },
      boxShadow: {
        'card': '0 4px 20px -2px rgba(32, 32, 35, 0.04)',
        'floating': '0 16px 40px -4px rgba(32, 32, 35, 0.08)',
        'lime-glow': '0 0 20px rgba(216, 255, 62, 0.4)',
        'lavender-glow': '0 0 20px rgba(184, 174, 245, 0.4)',
      }
    },
  },
  plugins: [],
}
