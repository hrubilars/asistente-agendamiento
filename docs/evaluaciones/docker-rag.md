# Verificación del RAG dentro de Docker

Fecha: 3 de diciembre de 2026.

## Configuración utilizada

- Imagen: `asistente-agendamiento:0.2`.
- Usuario del contenedor: UID 10001, sin privilegios de administrador.
- Configuración proporcionada mediante `--env-file .env`.
- Índice almacenado en el volumen `asistente-agendamiento-indice`,
  montado en `/app/vectorstore`.

## Indexación y persistencia

Se indexaron cinco documentos, que produjeron cinco fragmentos.

Un segundo contenedor reabrió y verificó esos cinco fragmentos
sin recalcular embeddings. El volumen conservó el índice después
de eliminar el contenedor de indexación.

## Verificación de la API

Se ejecutó:

    python verificar_imagen.py asistente-agendamiento:0.2 \
      --env-file .env \
      --volumen-indice asistente-agendamiento-indice

Resultado:

- 13 de 13 casos HTTP cumplidos.
- 6 de 6 comprobaciones de imagen cumplidas.
- Las dos consultas documentales pendientes respondieron HTTP 200
  y superaron las comprobaciones de la tabla de casos.
- El contenedor se ejecutó con UID 10001.
- No se encontraron `/app/.env` ni `/app/.git`.
- El HEALTHCHECK declaró el contenedor healthy.

## Corrección realizada

El indexador rechazaba cualquier carpeta `vectorstore/` existente.
Docker crea esa carpeta al montar el volumen.

Ahora se permite indexar en una carpeta vacía, conservando la
protección ante un índice existente o archivos no reconocidos.

## Alcance de esta evidencia

La verificación cubre una imagen y su API documental.
Todavía no comprueba la interfaz, Docker Compose ni el flujo
futuro de solicitudes y aprobación de reservas.