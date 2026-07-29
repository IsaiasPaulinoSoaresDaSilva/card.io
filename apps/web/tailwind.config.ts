import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "#0a0e14",
        surface: "#111722",
        "surface-2": "#1a2230",
        border: "#27303f",
        accent: "#2dd4bf",
        "accent-2": "#38bdf8",
        danger: "#f43f5e",
        warn: "#f59e0b",
        muted: "#94a3b8",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
