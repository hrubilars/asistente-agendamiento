# API del asistente

Esta guía describe las rutas implementadas en `servicio/main.py` y los
modelos de `servicio/esquemas.py`. En Docker, las peticiones pasan por Nginx
en `http://localhost:8088/api`; Nginx quita el prefijo `/api` antes de
reenviarlas a FastAPI. Al ejecutar FastAPI directamente, la base es
`http://127.0.0.1:8000`.

## Documentación interactiva

- Docker Compose: <http://localhost:8088/api/docs>
- FastAPI local: <http://127.0.0.1:8000/docs>
- Esquema OpenAPI en Docker: <http://localhost:8088/api/openapi.json>

La documentación interactiva permite consultar los esquemas y enviar
peticiones de ejemplo. La ruta de salud solo confirma que el servidor HTTP
responde; no comprueba la disponibilidad de Gemini ni del índice.

## Rutas

| Método | Ruta | Propósito | Respuesta correcta |
|---|---|---|---|
| `GET` | `/salud` | Comprueba que la API responde. | `200 OK` |
| `POST` | `/consultas` | Consulta información documental del profesional. | `200 OK` |
| `GET` | `/disponibilidad` | Consulta horarios para un servicio y una fecha. | `200 OK` |
| `POST` | `/solicitudes` | Registra una solicitud de hora pendiente. | `201 Created` |
| `GET` | `/solicitudes/{identificador}` | Consulta el estado sin mostrar el contacto. | `200 OK` |
| `POST` | `/solicitudes/{identificador}/decision` | Aprueba o rechaza una solicitud con la clave del profesional. | `200 OK` |

### `GET /salud`

No requiere parámetros. Devuelve el estado HTTP del servicio y el modo RAG
configurado:

```json
{
  "estado": "ok",
  "modo_rag": "simulado"
}
```

`modo_rag` puede reflejar el modo activo de la instancia.

### `POST /consultas`

Recibe una pregunta de entre 3 y 500 caracteres. `session_id` es opcional y
se reutiliza para mantener el contexto de seguimiento de esa conversación.

```json
{
  "pregunta": "¿Cuánto dura la clase individual?",
  "session_id": "sesion-demo-01"
}
```

Respuesta de ejemplo:

```json
{
  "respuesta": "La clase individual dura 60 minutos [1].",
  "fuentes": ["docs/corpus/profesor/clase-individual.md"]
}
```

Si los documentos no respaldan una respuesta, la API puede devolver una
abstención con `fuentes` vacías. Las entradas que incumplen las reglas
devuelven `422 Unprocessable Entity`; un error interno devuelve `500` con un
mensaje controlado.

### `GET /disponibilidad`

Recibe dos parámetros de consulta:

- `servicio`: nombre del servicio.
- `fecha`: fecha en formato `AAAA-MM-DD`.

Ejemplo para el perfil de profesor:

```text
GET /api/disponibilidad?servicio=Clase%20individual&fecha=2026-12-10
```

Respuesta de ejemplo:

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "horarios": ["10:00:00", "12:00:00"]
}
```

Los horarios dependen del perfil y de las solicitudes registradas. La ruta
responde `404` si no encuentra el servicio y `422` si faltan parámetros o
son inválidos.

### `POST /solicitudes`

Registra una solicitud para un horario disponible. La fecha y la hora deben
ser locales; la hora se envía en formato `HH:MM`. Usa datos de contacto
ficticios en las demostraciones.

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00",
  "contacto": "demo@example.invalid"
}
```

La respuesta `201 Created` incluye un identificador y el estado `pendiente`.
Si el horario no está disponible, devuelve `409 Conflict`; si los datos no
cumplen el esquema, devuelve `422 Unprocessable Entity`.

Respuesta de ejemplo:

```json
{
  "id": "id-generado-por-la-api",
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00:00",
  "estado": "pendiente"
}
```

### `GET /solicitudes/{identificador}`

Reemplaza `{identificador}` por el ID recibido al crear la solicitud. Devuelve
servicio, fecha, hora y estado, sin incluir el dato de contacto. Si el ID no
existe, responde `404 Not Found`.

Respuesta de ejemplo:

```json
{
  "id": "id-generado-por-la-api",
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00:00",
  "estado": "pendiente"
}
```

### `POST /solicitudes/{identificador}/decision`

Esta operación es para el profesional. Requiere el encabezado
`X-Clave-Profesional` y una decisión válida:

```json
{
  "decision": "aprobar"
}
```

El valor también puede ser `"rechazar"`. Una solicitud aprobada queda
`confirmada`; una rechazada queda `rechazada`. La API devuelve `403 Forbidden`
si falta la clave o no coincide, `503 Service Unavailable` si no se configuró
una clave, `404 Not Found` si no existe la solicitud y `409 Conflict` si no
se puede aplicar la decisión al estado actual.

Incluye el encabezado `X-Clave-Profesional` con la clave configurada fuera
del repositorio. La respuesta tiene la misma estructura que la consulta de
estado y refleja el resultado, por ejemplo `"estado": "confirmada"`.

Configura `CLAVE_PROFESIONAL` en el `.env` local. No escribas su valor en el
repositorio, en capturas ni en registros compartidos.

## Formato de errores

Los errores HTTP controlados usan este formato:

```json
{
  "codigo": 404,
  "mensaje": "No se encontró el recurso solicitado."
}
```

Los errores de validación `422` agregan `campos`, con la ubicación y el
motivo del dato inválido. No incluyen el valor enviado por el cliente.

## Transferencia y revisión por otra persona

La transferencia de instalación se debe comprobar con otra persona sobre el
commit que se vaya a revisar. Esa persona debe seguir el README desde un clon
limpio y anotar el commit, el resultado y cualquier ayuda que haya necesitado.
Esta guía documenta la API; no acredita que esa revisión cruzada ya se haya
realizado.
