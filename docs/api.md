# Referencia de la API HTTP

Ejemplos obtenidos al ejecutar la API FastAPI con el perfil profesor,
RAG simulado y una agenda SQLite temporal. El contacto es ficticio.
El identificador de la solicitud se omite para mantener el ejemplo
estable entre ejecuciones.

Base local detrás de Nginx: `http://localhost:8088/api`.

La clave del profesional se configura fuera del repositorio. No se
incluye el valor usado para generar este documento.

## Ejemplos de solicitudes

Consulta documental, con identificador opcional de sesión:

```json
{
  "pregunta": "¿Cuánto cuesta la clase individual?",
  "session_id": "mi-conversacion"
}
```

Disponibilidad: `GET /disponibilidad?servicio=Clase%20individual&fecha=2026-12-10`.

Crear solicitud; el contacto debe ser ficticio en pruebas:

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00",
  "contacto": "ejemplo@example.invalid"
}
```

Decisión del profesional, enviada con el encabezado
`X-Clave-Profesional` configurado en el entorno:

```json
{
  "decision": "aprobar"
}
```

## GET /salud · HTTP 200

```json
{
  "estado": "ok",
  "modo_rag": "simulado"
}
```

## POST /consultas · HTTP 200

```json
{
  "respuesta": "[1] La clase individual dura 60 minutos y cuesta $20.000 CLP.",
  "fuentes": [
    "docs/corpus/profesor/clase-individual.md"
  ]
}
```

## GET /disponibilidad · HTTP 200

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "horarios": [
    "10:00:00"
  ]
}
```

## POST /solicitudes · HTTP 201

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00:00",
  "estado": "pendiente"
}
```

## GET /solicitudes/{identificador} — pendiente · HTTP 200

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00:00",
  "estado": "pendiente"
}
```

## POST /solicitudes/{identificador}/decision — sin clave · HTTP 403

```json
{
  "codigo": 403,
  "mensaje": "No tienes permiso para realizar esta operación."
}
```

## POST /solicitudes/{identificador}/decision — autorizado · HTTP 200

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "hora": "10:00:00",
  "estado": "confirmada"
}
```

## GET /disponibilidad — cupo confirmado · HTTP 200

```json
{
  "servicio": "Clase individual",
  "fecha": "2026-12-10",
  "horarios": []
}
```

## POST /solicitudes — horario ocupado · HTTP 409

```json
{
  "codigo": 409,
  "mensaje": "El horario no está disponible o la solicitud ya fue resuelta."
}
```

## POST /consultas — pregunta bloqueada · HTTP 400

Si el filtro de entrada bloquea la pregunta, la API devuelve
`{"codigo":400,"mensaje":"La consulta fue bloqueada por el filtro de seguridad. Reformula tu pregunta."}`.
El bloqueo ocurre antes de consultar la agenda, recuperar documentos o llamar al modelo.

## POST /consultas — RAG no disponible · HTTP 503

En modo real, si falta `GEMINI_API_KEY` o el índice del perfil no está
disponible, la API devuelve `codigo: 503` y un mensaje con el paso de
instalación que debes revisar. Los fallos inesperados conservan HTTP 500.

## POST /consultas — entrada inválida · HTTP 422

```json
{
  "codigo": 422,
  "mensaje": "La solicitud contiene datos inválidos.",
  "campos": [
    {
      "campo": "body.pregunta",
      "mensaje": "String should have at least 3 characters"
    }
  ]
}
```

## GET /solicitudes/{identificador} — inexistente · HTTP 404

```json
{
  "codigo": 404,
  "mensaje": "No se encontró el recurso solicitado."
}
```

## Reglas de entrada

- `pregunta`: entre 3 y 500 caracteres después de quitar espacios externos.
- `session_id`: opcional, entre 1 y 128 caracteres.
- `servicio`: entre 1 y 128 caracteres; `fecha` usa `AAAA-MM-DD`.
- La hora se envía en formato `HH:MM`, sin zona horaria.
- `decision` acepta `aprobar` o `rechazar`.
- El endpoint de decisión requiere `X-Clave-Profesional`.

Detrás de Nginx, la API principal expone Swagger y OpenAPI en
`/api/docs` y `/api/openapi.json`. La instancia del profesor usa
`/api-profesor/docs` y `/api-profesor/openapi.json` y conserva los
mismos contratos HTTP.
Al ejecutar FastAPI directamente, están en `/docs` y `/openapi.json`.
