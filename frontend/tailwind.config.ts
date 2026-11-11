import type { Config } from "tailwindcss";
export default {
  content: ["./src/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: { extend: {
    colors: {background:"hsl(var(--background))",foreground:"hsl(var(--foreground))",card:"hsl(var(--card))",muted:"hsl(var(--muted))",border:"hsl(var(--border))",primary:"hsl(var(--primary))", accent:"hsl(var(--accent))"},
    borderRadius:{lg:"var(--radius)"}
  }}, plugins: []
} satisfies Config;
