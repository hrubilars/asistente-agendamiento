# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-05 01:34:38 |
| Commit del código | 46a2056 (sin cambios) |
| Python | 3.14.8 |
| Imágenes | api sha256:23cbe1b23a3728a1db7cc0ad0f7cbacc138b6043cdf8fe6e3dc338ffb538eec6 (healthy), frontend sha256:69171218378181168fbe97d775dd927df19584b6e831602c7d8b09d25e532108 (healthy) |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz web | real | Nginx en Docker Compose |
| API | real | FastAPI accesible a través de Nginx |
| Recuperación | simulado | AlmacenSimulado con datos en memoria |
| Modelo | simulado | ModeloSimulado sin llamadas a Gemini |

## Resultados

- Escenarios: 14 de 14 cumplidos (por la interfaz).
- Pruebas automáticas: 134 pasan, 0 fallan.
- Ajustes: 2 iteraciones, 1 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | sistema | pasa |
| E-02 | sistema | pasa |
| E-03 | informacion | pasa |
| E-04 | informacion | pasa |
| E-05 | informacion | pasa |
| E-06 | informacion | pasa |
| E-07 | informacion | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | error esperado | pasa |
| E-10 | error esperado | pasa |
| E-11 | error esperado | pasa |
| E-12 | control | pasa |
| E-13 | informacion | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

Al ejecutar los casos por la ruta que usa la interfaz, pude comprobar que
Nginx llega a la API en modo simulado. Tanto la consulta general del catálogo
como la comparación de servicios devolvieron la sesión familiar y el retrato
profesional con sus fuentes.

## Qué no se probó

Usé el recuperador y el modelo simulados. Esta corrida deja pendiente la
validación con Chroma y Gemini, la interacción en el navegador y el flujo
de reserva.

## Siguiente paso

Probar por la misma ruta una consulta del catálogo y otra fuera de alcance
en modo real, y revisar si la primera cita su fuente y la segunda se abstiene.