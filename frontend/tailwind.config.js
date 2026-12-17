/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        civic: {
          navy: "#1E3A5F",
          "navy-dark": "#152943",
          "navy-light": "#2B507E",
          sage: "#2D6A4F",
          "sage-light": "#40916C",
          amber: "#B45309",
          crimson: "#991B1B",
        },
      },
    },
  },
  plugins: [],
};
