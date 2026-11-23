import { defineConfig } from 'vite'

// Cambia el puerto por uno libre (los proyectos del usuario usan 45xx–46xx).
export default defineConfig({
  server: { port: 4660, strictPort: true },
  preview: { port: 4661 },
})
