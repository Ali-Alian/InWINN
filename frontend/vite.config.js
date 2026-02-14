import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // This allows the app to run on port 5173 (standard for Vite)
    port: 5173,
    // This allows the app to be accessible externally (important for Docker/Railway)
    host: true, 
  },
  build: {
    // This tells Vite to put the final production code in a folder named 'dist'
    outDir: 'dist',
    // Disabling sourcemaps makes the build lighter and safer for production
    sourcemap: false
  }
})