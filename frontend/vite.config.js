import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5185,
    strictPort: true,
    host: "127.0.0.1",
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8025",
        changeOrigin: true,
      },
      "/media": {
        target: "http://127.0.0.1:8025",
        changeOrigin: true,
      },
    },
  },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: "./tests/setup.js",
    include: ["tests/unit/**/*.{test,spec}.{js,jsx}", "tests/integration/**/*.{test,spec}.{js,jsx}"],
  },
});
