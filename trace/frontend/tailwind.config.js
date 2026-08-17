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
        darkBg: "#06070a",
        darkCard: "rgba(17, 19, 28, 0.75)",
        darkBorder: "rgba(255, 255, 255, 0.06)",
        accentBlue: "#3b82f6",
        accentPurple: "#8b5cf6",
        accentGreen: "#10b981",
        accentRed: "#ef4444",
        accentYellow: "#f59e0b",
      },
      fontFamily: {
        sans: ['Outfit', 'Inter', 'system-ui', 'sans-serif'],
        mono: ['Fira Code', 'Monaco', 'monospace'],
      },
      backdropBlur: {
        xs: '2px',
      }
    },
  },
  plugins: [],
}
