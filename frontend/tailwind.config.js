/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        'bull-green': '#10B981',
        'bear-red': '#EF4444',
        'neutral-gray': '#6B7280',
        'cyber-blue': '#00D4FF',
        'neon-purple': '#B026FF',
        'electric-green': '#39FF14',
        'plasma-pink': '#FF006E',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'float': 'float 6s ease-in-out infinite',
        'glow': 'pulseGlow 2s ease-in-out infinite alternate',
        'slide-up': 'slideInUp 0.8s ease-out forwards',
        'fade-scale': 'fadeInScale 0.6s ease-out forwards',

        'matrix': 'matrix 10s linear infinite',
      },
      backdropBlur: {
        'xs': '2px',
      },
      boxShadow: {
        'neon': '0 0 20px rgba(59, 130, 246, 0.6)',
        'neon-strong': '0 0 40px rgba(59, 130, 246, 0.8)',
        'cyber': '0 25px 50px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.1)',
      },
      fontFamily: {
        'cyber': ['Orbitron', 'monospace'],
      },
    },
  },
  plugins: [],
}