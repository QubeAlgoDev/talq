import type { Config } from "tailwindcss";
import tokens from "../design-tokens.json";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: tokens.color.bg,
        surface: tokens.color.surface,
        accent: tokens.color.accent,
        success: tokens.color.success,
        warning: tokens.color.warning,
        danger: tokens.color.danger,
        purple: tokens.color.purple,
      },
      borderRadius: {
        sm: `${tokens.radius.sm}px`,
        md: `${tokens.radius.md}px`,
        lg: `${tokens.radius.lg}px`,
        xl: `${tokens.radius.xl}px`,
      },
      spacing: {
        xs: `${tokens.space.xs}px`,
        sm: `${tokens.space.sm}px`,
        md: `${tokens.space.md}px`,
        lg: `${tokens.space.lg}px`,
        xl: `${tokens.space.xl}px`,
        "2xl": `${tokens.space["2xl"]}px`,
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};
export default config;