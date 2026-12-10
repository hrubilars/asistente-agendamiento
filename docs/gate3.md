# Verificación del Gate 3

Corrida del 10 de diciembre de 2026 sobre `5c43e12` en la rama `gate-3`.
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
| C7 · Documentacion tecnica | readme: PASA, transferencia: NO APLICA | 5.00 |
| C8 · Demo y defensa tecnica | guion: PASA, demo: PASA, respaldo: PASA | 10.00 |

Puntaje técnico respaldado por los controles aplicables: **100/100**.

C7 obtuvo **5/5** con el README aprobado. La revisión cruzada por otra
persona está exenta según la confirmación de la profesora. El ensayo
desde un clon limpio y la ejecución con Docker pasaron en esta corrida.
El resultado corresponde al verificador técnico de preentrega.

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
