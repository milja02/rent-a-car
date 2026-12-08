import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/login": "http://localhost:8000",
      "/customers": "http://localhost:8000",
      "/api": "http://localhost:8000",
      "/vehicles": "http://localhost:8000",
      "/reservations": "http://localhost:8000",
      "/rentals": "http://localhost:8000",
      "/invoices": "http://localhost:8000",
      "/maintenance-orders": "http://localhost:8000",
      "/tariffs": "http://localhost:8000",
    },
  },
});
