// File: vite.config.js
// Description: Configure Vite and route development API requests to backend services.
// Author: NexusLocker project team (individual author unlisted)

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  server: {
    host: "0.0.0.0",
    port: 5173,
    strictPort: true,

    proxy: {
      "/api/cart": {
        target: "http://orders:8000",
        changeOrigin: true,
      },
      "/api/orders": {
        target: "http://orders:8000",
        changeOrigin: true,
      },
      "/api/checkout": {
        target: "http://orders:8000",
        changeOrigin: true,
      },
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