# Respaldo del ensayo de la demo

Ensayo local con FastAPI, perfil profesor, modelo simulado y SQLite temporal.
La ejecución en Docker y la presentación en vivo se comprueban por separado.

| Paso | Comprobación | Resultado observado | Segundos |
|---|---|---|---:|
| 01 | Salud de la API en modo simulado | La API respondió HTTP 200 en modo simulado. | 0.003 |
| 02 | Consulta documental con la fuente del profesor | Respondió 60 minutos y citó `docs/corpus/profesor/clase-individual.md`. | 0.011 |
| 03 | Cupo disponible para la clase individual | La agenda mostró el cupo de las 10:00. | 0.003 |
| 04 | Solicitud pendiente desde el chat | El identificador devuelto por el chat permitió recuperar la solicitud pendiente. | 0.006 |
| 05 | Aprobación sin clave denegada | La API devolvió HTTP 403 y conservó el estado pendiente. | 0.002 |
| 06 | Confirmación autorizada y cupo retirado | La decisión autorizada confirmó la solicitud y retiró el cupo de la agenda. | 0.003 |
| 07 | Abstención ante una pregunta sin evidencia | El asistente indicó que no tenía información y dejó vacías las fuentes. | 0.001 |

Total del flujo automatizado: 0.029 segundos.
