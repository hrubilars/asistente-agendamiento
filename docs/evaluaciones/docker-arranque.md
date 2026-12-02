# Verificación inicial de Docker

Fecha: 2 de diciembre de 2026.

## Entorno e imagen

- Imagen construida: `asistente-agendamiento:0.1`.
- Imagen base: `python:3.14.10-slim-bookworm`.
- Python comprobado dentro del contenedor: 3.14.10.
- Usuario de ejecución: UID 10001.
- Contenedor: `asistente-api-prueba`.
- Dirección local: http://127.0.0.1:8099.

## Comprobaciones realizadas

- Construcción de la imagen completada correctamente.
- Importación de la aplicación en un contenedor temporal sin red.
- Arranque de Uvicorn dentro del contenedor.
- Estado de salud de Docker: `healthy`.
- Respuestas HTTP 200 en `/salud`, `/docs` y `/openapi.json`.
- Once casos HTTP seleccionados correctos: salud y diez casos inválidos.
- Ejecución con usuario sin privilegios de administrador.
- Ausencia de `/app/.env` y `/app/.git`.

Las pruebas HTTP utilizan la tabla compartida de `casos.py`.
Los casos inválidos comprueban rechazos con estados 404, 405 y 422.

## Límites de esta verificación

No se proporcionaron credenciales ni el índice Chroma al contenedor.
Las dos consultas documentales de la tabla todavía no se comprobaron
dentro de Docker.

El estado `healthy` acredita la respuesta del servidor HTTP,
no la disponibilidad de Gemini ni el funcionamiento completo del RAG.

La comprobación de archivos sensibles se limitó a `.env` y `.git`
en `/app`; no sustituye una búsqueda completa de secretos.

Se incorporaron los verificadores del Dockerfile y de la imagen.
Quedan pendientes la configuración externa, las dos consultas
documentales y las demás comprobaciones necesarias para cerrar
la práctica completa.

## Dependencias

`requirements.txt` contiene las dependencias de ejecución.
`requirements-dev.txt` incorpora las anteriores y agrega pytest
y httpx2 para ejecutar las pruebas desde el entorno de desarrollo.

## Verificación automatizada del Dockerfile

Se ejecutó verificar_dockerfile.py con el Dockerfile del proyecto:
siete de siete reglas cumplidas.

Se creó una copia temporal con USER root para comprobar la detección
de fallos. DF-4 falló y el script terminó con código 1.
El Dockerfile original permaneció intacto.

## Verificación automatizada de la imagen — modo parcial

Se ejecutó:

    python verificar_imagen.py asistente-agendamiento:0.1 --solo-http

Resultado confirmado por el autor: seis de seis comprobaciones
cumplidas en modo parcial.

El script creó un contenedor temporal, comprobó la respuesta de
salud, el usuario sin privilegios, la ausencia de .env y .git en
/app, los once casos HTTP seleccionados y el estado healthy.
Después realizó la limpieza del contenedor de prueba.

Este resultado no acredita todavía las dos consultas documentales.
La inspección de archivos tampoco sustituye una búsqueda completa
de secretos.