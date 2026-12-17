import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The React app lives in /web so the Python ML package in /src stays untouched.
export default defineConfig({
  root: "web",
  plugins: [react()],
  build: { outDir: "../dist", emptyOutDir: true },
  // Local development only: forward /api calls to `python dev_server.py`.
  server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
});
