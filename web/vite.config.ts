import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "vite";

function siteBase(): string {
  const env = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process
    ?.env;
  return env?.VITE_BASE || "/";
}

export default defineConfig({
  plugins: [react(), tailwindcss()],
  base: siteBase(),
});
