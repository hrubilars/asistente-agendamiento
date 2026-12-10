# Matriz de pruebas

Fecha: 2026-12-10
Huella de la matriz: 0d0788ab3687
Escenarios: 10 de 10 cumplidos

Ejecuté la API en memoria con el perfil de profesor y el RAG simulado. La agenda usa una base SQLite temporal que se elimina al terminar.

| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | Consulta el precio de la clase individual | `POST /consultas` | HTTP 200, contiene '20.000', fuentes: ['docs/corpus/profesor/clase-individual.md'] | RF-01 | PASA |  |
| MP-02 | invalido | Envía una consulta sin el campo pregunta | `POST /consultas` | HTTP 422, contiene 'body.pregunta' | RF-01 | PASA |  |
| MP-03 | borde | Envía una pregunta de un carácter sobre el límite | `POST /consultas` | HTTP 422, contiene 'body.pregunta', contiene '500' | RF-01 | PASA |  |
| MP-04 | borde | Pregunta por una dirección que no figura en el corpus | `POST /consultas` | HTTP 200, contiene 'No tengo información suficiente', fuentes: [] | RF-01, CA-02 | PASA |  |
| MP-05 | valido | Consulta la disponibilidad de una clase | `GET /disponibilidad` | HTTP 200, contiene '10:00:00' | RF-02, CA-03 | PASA |  |
| MP-06 | valido | Registra una solicitud pendiente con contacto ficticio | `POST /solicitudes` | HTTP 201, contiene 'pendiente' | RF-03, CA-04 | PASA |  |
| MP-07 | invalido | Intenta aprobar una solicitud sin la clave profesional | `POST /solicitudes/00000000000000000000000000000000/decision` | HTTP 403, contiene 'No tienes permiso' | RF-04, CA-07 | PASA |  |
| MP-08 | valido | Consulta un servicio y establece el contexto de sesión | `POST /consultas` | HTTP 200, contiene '20.000', fuentes: ['docs/corpus/profesor/clase-individual.md'] | RF-05, CA-08 | PASA |  |
| MP-09 | valido | Resuelve una pregunta de seguimiento en la misma sesión | `POST /consultas` | HTTP 200, contiene '60 minutos', fuentes: ['docs/corpus/profesor/clase-individual.md'] | RF-05, CA-08 | PASA |  |
| MP-10 | borde | Pide aclarar el servicio en una sesión sin contexto previo | `POST /consultas` | HTTP 200, contiene '¿Por cuál servicio estás consultando?', fuentes: [] | RF-05, CA-08 | PASA |  |
