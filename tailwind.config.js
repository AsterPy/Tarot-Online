/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './app/templates/**/*.html',
    './app/static/**/*.js',
    './app/static/**/*.css',
    './app/**/*.py',
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ["'Google Sans'", "'Product Sans'", "sans-serif"],
        'google-sans': ["'Google Sans'", "'Product Sans'", "sans-serif"],
        andika: ["'Google Sans'", "'Product Sans'", "sans-serif"],
        inter: ["'Google Sans'", "'Product Sans'", "sans-serif"],
      },
      fontSize: {
        // Fluid responsive typography
        'adaptive-p': ['clamp(1rem, 0.95rem + 0.25vw, 1.125rem)', { lineHeight: '1.75' }],
        'adaptive-lead': ['clamp(1.05rem, 1rem + 0.35vw, 1.25rem)', { lineHeight: '1.75' }],
        'adaptive-h1': ['clamp(2rem, 1.35rem + 2.4vw, 3.5rem)', { lineHeight: '1.2' }],
        'adaptive-h2': ['clamp(1.4rem, 1.15rem + 1.1vw, 2.25rem)', { lineHeight: '1.3' }],
        'adaptive-h3': ['clamp(1.2rem, 1.05rem + 0.6vw, 1.65rem)', { lineHeight: '1.35' }],
        md: ['clamp(1rem, 0.95rem + 0.25vw, 1.125rem)', { lineHeight: '1.75' }],
      },
    },
    container: {
      screens: {
        sm: '600px',
        md: '728px',
        lg: '984px',
        xl: '1140px',
        '2xl': '1320px',
        '3xl': '1520px'
      }
    },
  },
  plugins: [],
};

