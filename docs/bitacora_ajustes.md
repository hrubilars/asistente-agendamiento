# Bitácora de ajustes

Las ejecuciones utilizan la API y el flujo RAG reales, con almacén
y modelo simulados. No demuestran calidad de Chroma ni de Gemini.

## Línea de base

La primera batería tuvo 12 de 12 escenarios cumplidos y dos corridas
iguales. Después se añadieron E-13 y E-14, estableciendo una nueva
línea de base de 13 de 14.

Las cifras antes y después de cada iteración corresponden al mismo
conjunto de escenarios.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-13: la consulta general del catálogo devolvía abstención | Selección del almacén simulado | Reconocer consultas generales y recuperar los dos servicios | 13 de 14 | 14 de 14 | conservar |
| 2 | E-13 y E-14 perdieron el retrato profesional y su fuente | Cantidad de fragmentos recuperados | Reducir el límite de recuperación de `k=2` a `k=1` en la ejecución simulada | 14 de 14 | 12 de 14 | descartar |

## Evidencias de la primera iteración

- Antes: docs/evaluaciones/escenarios-20261204T025429230726Z.json.
- Después: docs/evaluaciones/escenarios-20261204T030046154476Z.json.
- La prueba parcial de consulta general falló antes del cambio.
- Después del cambio, los catorce escenarios pasaron en dos corridas iguales.

## Evidencias de la segunda iteración

- Antes del ensayo: [14 de 14](evaluaciones/escenarios-20261204T030046154476Z.json).
- Con `k=1`: [12 de 14](evaluaciones/escenarios-20261204T030510164873Z.json).
- Tras restaurar `k=2` y reconstruir la API de pruebas:
  [14 de 14](evaluaciones/escenarios-20261204T031213143244Z.json).

## Seguimiento de ejecuciones

- 02:53 y 02:54 UTC: 13 de 14; falló E-13.
- 03:00 UTC: 14 de 14, con dos corridas iguales.
- 03:05 UTC: 12 de 14; fallaron E-13 y E-14.
- 03:12 UTC: 14 de 14, con dos corridas iguales.
- Antes de aceptar la última cifra, reconstruir y reiniciar la API de pruebas.
  La diferencia entre resultados puede indicar que alguna ejecución usó
  una versión anterior del servicio.
- Validación final (2026-12-04 14:14 UTC): 14 de 14 escenarios,
  dos corridas iguales. Evidencia:
  docs/evaluaciones/escenarios-20261204T141431344082Z.json.
