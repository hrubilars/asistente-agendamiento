# Registro de pruebas de la API

- Fecha: 2026-12-01T10:48:41-03:00
- Servicio probado: http://127.0.0.1:8000
- Cliente: httpx2, mediante peticiones HTTP reales.
- Resultado: 13 de 13 casos cumplidos.

Los casos válidos de consulta utilizan el RAG del servicio.
El cumplimiento comprueba el estado HTTP y un fragmento estable
de la respuesta; no sustituye la evaluación de calidad del RAG.

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado | Observación |
|---|---|---|---|---|---|---|
| V-01 | El servicio responde a la comprobación de salud. | GET /salud | 200 | 200 | PASA | Estado y fragmento esperado correctos. |
| V-02 | La consulta devuelve una fuente del servicio solicitado. | POST /consultas | 200 | 200 | PASA | Estado y fragmento esperado correctos. |
| V-03 | Una consulta sin cobertura devuelve fuentes vacías. | POST /consultas | 200 | 200 | PASA | Estado y fragmento esperado correctos. |
| I-01 | Falta el campo obligatorio pregunta. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-02 | La pregunta está vacía. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-03 | La pregunta contiene únicamente espacios. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-04 | La pregunta no alcanza los tres caracteres. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-05 | La pregunta supera los 500 caracteres. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-06 | La pregunta es un número en lugar de texto. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-07 | La pregunta tiene un valor nulo. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-08 | El cuerpo contiene un JSON incompleto. | POST /consultas | 422 | 422 | PASA | Estado y fragmento esperado correctos. |
| I-09 | Se utiliza GET en una ruta que requiere POST. | GET /consultas | 405 | 405 | PASA | Estado y fragmento esperado correctos. |
| I-10 | Se solicita una ruta inexistente. | GET /ruta-inexistente | 404 | 404 | PASA | Estado y fragmento esperado correctos. |
