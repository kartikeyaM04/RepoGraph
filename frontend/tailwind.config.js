/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        frontend: '#3B82F6',
        backend: '#10B981',
        config: '#F59E0B',
        model: '#8B5CF6',
      },
    },
  },
  plugins: [],
}
