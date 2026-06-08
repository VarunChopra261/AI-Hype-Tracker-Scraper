/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      animation: {
        'pulse-glow': 'pulse-glow 2s ease-in-out infinite',
      },
      keyframes: {
        'pulse-glow': {
          '0%, 100%': { boxShadow: '0 0 15px rgba(225,29,72,0.6)' },
          '50%': { boxShadow: '0 0 25px rgba(225,29,72,0.8)' },
        }
      }
    },
  },
  plugins: [],
}
