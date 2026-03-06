/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'hospital-blue': '#2563eb',
        'hospital-gray': '#6b7280',
      },
    },
  },
  plugins: [],
}



