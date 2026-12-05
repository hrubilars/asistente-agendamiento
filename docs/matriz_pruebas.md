# Matriz de pruebas

Fecha: 2026-12-04
Huella de la matriz: e4e064a9280f
Escenarios: 4 de 4 cumplidos

Ejecuté la API en memoria con el RAG simulado. Esta corrida cubre las consultas documentales y la validación de entrada.

| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | Consulta el precio del retrato profesional | `POST /consultas` | HTTP 200, contiene '35.000', fuentes: ['docs/corpus/retrato-profesional.md'] | RF-01, CA-01 | PASA |  |
| MP-02 | invalido | Envía una consulta sin el campo pregunta | `POST /consultas` | HTTP 422, contiene 'body.pregunta' | RF-01 | PASA |  |
| MP-03 | borde | Envía una pregunta de un carácter sobre el límite | `POST /consultas` | HTTP 422, contiene 'body.pregunta', contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | Pregunta por una dirección que no figura en el corpus | `POST /consultas` | HTTP 200, contiene 'No tengo información suficiente', fuentes: [] | RF-01, CA-02 | PASA |  |
