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

Puntaje respaldado: 97.50/100. Umbral: 60/100.

## Condiciones no compensables propuestas

- **NC-1 · PASA.** La solucion se ejecuta de punta a punta en el entorno contenerizado.
- **NC-2 · PASA.** El servicio expone endpoints funcionales y validados.
- **NC-3 · PENDIENTE.** La demo se ejecuta en vivo sobre la solucion construida, no sobre material grabado. Que la demostracion corra en vivo, en la defensa.
- **NC-4 · PENDIENTE.** Sin credenciales ni datos reales en el repositorio ni en el corpus. Que los datos del corpus sean simulados.

## Entregables

- **Codigo y contenedor · PASA.** `Dockerfile`, `compose.yml`, `servicio/main.py`
- **README tecnico · PASA.** `README.md`
- **Matrices de prueba y riesgo · PASA.** `docs/matriz_pruebas.md`, `docs/matriz-riesgos.md`
- **Demo en vivo · PASA.** `ensayo_demo.py`, `docs/demo_respaldo.md`
- **Presentacion ejecutiva · PASA.** `docs/defensa.md`

## Validación humana

Revisar la evidencia de instalación limpia y el carácter ficticio del corpus.
La entrega acordada incluye un único video. La rúbrica escrita menciona
una demo en vivo, por lo que el informe deja su evaluación pendiente.

## Alcance de los pendientes

- El verificador conserva la transferencia como pendiente en su cálculo.
  Según la confirmación de la profesora, no se requiere una revisión
  cruzada por otra persona. El ensayo del autor desde un clon limpio pasó.
- La rúbrica escrita registra la demo en vivo como condición de evaluación.
  Para esta entrega se prepara un único video de demostración.
- El escaneo automatizado de secretos pasó. La condición NC-4 queda
  pendiente en el informe para la confirmación humana del corpus.
