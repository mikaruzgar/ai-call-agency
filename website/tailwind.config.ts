import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          DEFAULT: "#0A1628",
          light: "#0D1F3C",
          mid: "#112040",
          deep: "#060F1E",
        },
        blue: {
          DEFAULT: "#0066FF",
          glow: "#0080FF",
          dim: "#0052CC",
          faint: "#003D99",
        },
        surface: {
          DEFAULT: "#0D1F3C",
          raised: "#142848",
          inset: "#081220",
        },
        ink: {
          primary: "#E8F0FF",
          secondary: "#8BA3CC",
          muted: "#4A6080",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        display: ["Inter", "system-ui", "sans-serif"],
      },
      boxShadow: {
        raised: "0 2px 0 rgba(255,255,255,0.08) inset, 0 -2px 0 rgba(0,0,0,0.4) inset, 0 4px 12px rgba(0,0,0,0.5), 0 1px 3px rgba(0,0,0,0.8)",
        "raised-lg": "0 3px 0 rgba(255,255,255,0.1) inset, 0 -3px 0 rgba(0,0,0,0.5) inset, 0 8px 24px rgba(0,0,0,0.6), 0 2px 6px rgba(0,0,0,0.9)",
        pressed: "inset 0 3px 6px rgba(0,0,0,0.6), inset 0 1px 3px rgba(0,0,0,0.8)",
        inset: "inset 0 2px 4px rgba(0,0,0,0.6), inset 0 1px 2px rgba(0,0,0,0.8), 0 1px 0 rgba(255,255,255,0.06)",
        "blue-glow": "0 0 20px rgba(0,102,255,0.4), 0 0 40px rgba(0,102,255,0.2), 0 4px 12px rgba(0,0,0,0.5)",
        "blue-glow-lg": "0 0 30px rgba(0,102,255,0.5), 0 0 60px rgba(0,102,255,0.25), 0 8px 24px rgba(0,0,0,0.6)",
        card: "0 4px 16px rgba(0,0,0,0.5), 0 1px 4px rgba(0,0,0,0.7), inset 0 1px 0 rgba(255,255,255,0.08)",
        "card-hover": "0 8px 32px rgba(0,0,0,0.6), 0 2px 8px rgba(0,0,0,0.8), inset 0 1px 0 rgba(255,255,255,0.1), 0 0 20px rgba(0,102,255,0.15)",
      },
      backgroundImage: {
        "navy-gradient": "linear-gradient(135deg, #0D1F3C 0%, #0A1628 50%, #081220 100%)",
        "card-gradient": "linear-gradient(145deg, #142848 0%, #0D1F3C 60%, #0A1628 100%)",
        "blue-gradient": "linear-gradient(135deg, #0080FF 0%, #0066FF 50%, #0052CC 100%)",
        "hero-radial": "radial-gradient(ellipse 80% 50% at 50% -10%, rgba(0,102,255,0.15) 0%, transparent 70%)",
      },
      animation: {
        "glow-pulse": "glow-pulse 3s ease-in-out infinite",
        float: "float 6s ease-in-out infinite",
      },
      keyframes: {
        "glow-pulse": {
          "0%, 100%": { boxShadow: "0 0 20px rgba(0,102,255,0.3)" },
          "50%": { boxShadow: "0 0 40px rgba(0,102,255,0.5), 0 0 60px rgba(0,102,255,0.2)" },
        },
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-8px)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;
