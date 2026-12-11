import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Configuración del servidor de desarrollo de la interfaz.
export default defineConfig({
  // Permite trabajar con los componentes de React.
  plugins: [react()],

  server: {
    // La interfaz se abre en este puerto.
    port: 5173,

    // Si está ocupado, informa el problema en lugar de cambiar de puerto.
    strictPort: true,

    proxy: {
      // Las peticiones que comiencen por /api se envían al backend.
      '/api-profesor': {
        target: 'http://127.0.0.1:8001',
        changeOrigin: true,
        rewrite: (ruta) => ruta.replace(/^\/api-profesor/, ''),
      },
      '/api': {
        // Dirección del backend iniciado localmente según el README.
        target: 'http://127.0.0.1:8000',

        // Ajusta el encabezado Host para el servidor de destino.
        changeOrigin: true,

        // El backend tiene /salud, no /api/salud.
        // Por eso quitamos el prefijo antes de reenviar la petición.
        rewrite: (ruta) => ruta.replace(/^\/api/, ''),
      },
    },
  },
})