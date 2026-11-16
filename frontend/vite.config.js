import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  server: {
    host: "0.0.0.0",
    port: 5173,
    strictPort: true,

    proxy: {
      "/api/auth": {
        target: "http://accounts:8000",
        changeOrigin: true,
      },

      "/api/products": {
        target: "http://catalog:8000",
        changeOrigin: true,
      },
    },
  },
});