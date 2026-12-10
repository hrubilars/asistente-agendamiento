# Interfaz del asistente

Con Docker Compose, abre http://localhost:8088. Nginx sirve la interfaz y
reenvía las peticiones de `/api` a FastAPI.

Para trabajar en la interfaz con Vite, inicia primero FastAPI en el puerto
8000 siguiendo el [README principal](../README.md). Desde `frontend/`:

```bash
npm ci
npm run dev
```

Abre http://localhost:5173. Vite reenvía las peticiones de `/api` al backend
local. Para generar los archivos que sirve Nginx, ejecuta `npm run build`.
