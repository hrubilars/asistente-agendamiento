# Verificación del Gate 3

Corrida del 10 de diciembre de 2026 sobre `7b2f05c` en la rama `gate-3`.
Se ejecutó el verificador con Docker y ensayo en frío.

Estimación de preentrega basada en comprobaciones del repositorio.
Las comprobaciones de presencia solo acreditan que existe el archivo.

| Criterio | Resultado de las comprobaciones | Puntos respaldados |
|---|---|---:|
| C1 · Problema, requerimientos y arquitectura | ficha: PASA, decisiones: PASA | 10.00 |
| C2 · Funcionamiento end-to-end | frio: PASA, demo: PASA, stack: PASA, ejecucion: PASA | 25.00 |
| C3 · Integracion IA, orquestacion y RAG | mitigaciones: PASA, ia: PASA | 15.00 |
| C4 · Backend FastAPI y Docker | servicio: PASA, api_md: PASA, dockerfile: PASA, compose: PASA | 15.00 |
| C5 · QA, pruebas y evaluacion de calidad | pytest: PASA, matriz: PASA, parciales: PASA | 10.00 |
| C6 · Seguridad, riesgos y trazabilidad | riesgos: PASA, secretos: PASA, registro: PASA | 10.00 |
| C7 · Documentacion tecnica | readme: PASA, transferencia: PENDIENTE | 2.50 |
| C8 · Demo y defensa tecnica | guion: PASA, demo: PASA, respaldo: PASA | 10.00 |

Resultado original de la corrida automatizada: **97,50/100**, con umbral
de 60/100. El cálculo original dejó la transferencia en pendiente.

La profesora confirmó que la revisión cruzada por otra persona está
exenta. Al aplicar ese criterio a la evidencia de esta corrida, C7 queda
en **5/5** por el README aprobado y el puntaje técnico recalculado es
**100/100**. El ensayo desde un clon limpio también pasó. Este recálculo
usa los resultados registrados de `7b2f05c` y no corresponde a una
nueva corrida ni a la calificación del curso.

## Condiciones no compensables propuestas

- **NC-1 · PASA.** La solucion se ejecuta de punta a punta en el entorno contenerizado.
- **NC-2 · PASA.** El servicio expone endpoints funcionales y validados.
- **NC-3 · PENDIENTE.** La demo se ejecuta en vivo sobre la solucion construida, no sobre material grabado. Que la demostracion corra en vivo, en la defensa.
- **NC-4 · PENDIENTE.** Sin credenciales ni datos reales en el repositorio ni en el corpus. Que los datos del corpus sean simulados.

## Evidencia revisada en esta corrida

- **Codigo y contenedor · PASA.** `Dockerfile`, `compose.yml`, `servicio/main.py`
- **README tecnico · PASA.** `README.md`
- **Matrices de prueba y riesgo · PASA.** `docs/matriz_pruebas.md`, `docs/matriz-riesgos.md`
- **Ensayo de la demostración · PASA.** `ensayo_demo.py`, `docs/demo_respaldo.md`.
- **Guion de defensa · PASA.** `docs/defensa.md`.

## Alcance de la verificación

La corrida cubre el código, la instalación limpia, Docker y el ensayo
automatizado. La presentación y la demostración para evaluación se
revisan por separado. La confirmación del carácter ficticio del corpus
corresponde a la revisión humana.
