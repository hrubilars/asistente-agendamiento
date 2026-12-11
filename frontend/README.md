# Interfaz del asistente

Con Docker Compose, abre http://localhost:8088. Nginx sirve la interfaz y
reenvía `/api` a la instancia principal y `/api-profesor` al profesor.
En la configuración predeterminada, la portada ofrece Fotografía y
Profesor particular. Cada chat conserva su conversación mientras la
página siga abierta. Si Compose se construye con
`PERFIL_PROFESIONAL=profesor`, la portada ofrece solo el chat del
profesor en la ruta principal, como en la configuración anterior.

Para trabajar en la interfaz con Vite, inicia primero FastAPI en el puerto
8000 siguiendo el [README principal](../README.md). Para habilitar
también el chat del profesor en desarrollo, inicia otra instancia local:

```bash
PERFIL_PROFESIONAL=profesor RAG_MODO=simulado python -m uvicorn servicio.main:app --port 8001
```

Desde `frontend/`:

```bash
npm ci
npm run dev
```

Abre http://localhost:5173. Vite reenvía las peticiones de `/api` al backend
local y `/api-profesor` al puerto 8001. Para generar los archivos que sirve Nginx, ejecuta `npm run build`.
