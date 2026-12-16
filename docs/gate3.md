# Verificación del Gate 3

## Entrega registrada · 16 de diciembre de 2026

La entrega se registró en Skillnest con el enlace a la
[rama `gate-3`](https://github.com/hrubilars/asistente-agendamiento/tree/gate-3).
La versión entregada, [`f8376f3`](https://github.com/hrubilars/asistente-agendamiento/commit/f8376f3),
pasó las 201 pruebas, el ensayo desde un clon limpio (5 de 5 pasos en modo
simulado) y el verificador de secretos.

La [demostración grabada](Gate3_Hector_Rubilar_Demo.mov) dura 4 minutos y
39 segundos. Muestra el arranque con Docker, una consulta real con fuente,
el bloqueo HTTP 400, el flujo de agenda y el registro JSONL. En la
[clase del 14 de diciembre](https://drive.google.com/file/d/1rPdkBxqnb255KoL7V-k9Q3NFC1tB8YHf/view)
se confirmó la modalidad de entrega con video o demostración en vivo.

## Solicitud de hora en un mensaje

En la copia de trabajo, la suite registró 201 pruebas aprobadas. La
regresión verifica que una solicitud en lenguaje natural con los cuatro
datos quede pendiente, que una consulta de disponibilidad y una solicitud
sin correo no creen registros, que el comando explícito siga funcionando
y que no se pueda solicitar un cupo después de confirmarlo.

## Consulta de disponibilidad · 16 de diciembre de 2026

La rama incluye el cambio [`9b07486`](https://github.com/hrubilars/asistente-agendamiento/commit/9b07486).
Tras reconstruir Docker, los tres servicios quedaron saludables. En el chat,
Profesor particular respondió con el cupo de las 10:00 a una pregunta en
lenguaje natural por el 10 de diciembre. En Fotografía, la consulta por
una sesión familiar reconoció el servicio e informó que no había horarios
disponibles. La corrida de pruebas en la copia de trabajo del parche
registró 200 pruebas aprobadas, incluida la regresión que compara la
consulta natural con el comando y comprueba el retiro del cupo tras aprobar.

## Validación de cierre · 14 de diciembre de 2026

Versión técnica probada: [`a33b50e`](https://github.com/hrubilars/asistente-agendamiento/commit/a33b50e).

| Comprobación | Evidencia |
|---|---|
| Instalación local desde un clon limpio | `probar_en_frio.py` pasó los 5 pasos en modo simulado, desde la instalación de dependencias hasta una consulta con cita. |
| Pruebas automatizadas | 199 pruebas aprobadas, incluidas las tres regresiones de HTTP 503. El verificador de mitigaciones aprobó sus 21 comprobaciones. |
| Docker desde un clon de GitHub | Arranque aislado con el Compose de pruebas. Ambas APIs devolvieron salud y consultas HTTP 200 con citas de sus respectivos corpus. El filtro devolvió HTTP 400. |
| Gemini y observabilidad | En la instalación principal, Fotografía respondió $55.000 CLP con la fuente correspondiente. El JSONL de demostración registró una latencia total de 3260,68 ms, 288 tokens de entrada, 15 de salida y un costo estimado de USD 0,0001239. |
| Persistencia y actualización de Chroma | En la instalación principal, dos ejecuciones consecutivas de `actualizar` reabrieron el índice persistente de Fotografía. Ambas conservaron 5 fragmentos y registraron 0 nuevos y 0 retirados. |
| Secretos y datos de prueba | Pasó el verificador de secretos del repositorio. El proyecto documenta los datos del corpus como ficticios en la [visión del producto](vision-producto.md). |

El clon aislado ejercitó el arranque sin credenciales. Las comprobaciones con
Gemini y Chroma se hicieron en la instalación principal.

## Corrida de referencia · 10 de diciembre de 2026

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

### Condiciones registradas en la corrida de referencia

- **NC-1 · PASA.** La solucion se ejecuta de punta a punta en el entorno contenerizado.
- **NC-2 · PASA.** El servicio expone endpoints funcionales y validados.
- **NC-3 · Pendiente al 10 de diciembre.** La demostración se incorporó a la entrega del 16 de diciembre mediante el video enlazado arriba.
- **NC-4 · PENDIENTE.** Sin credenciales ni datos reales en el repositorio ni en el corpus. Que los datos del corpus sean simulados.

### Evidencia revisada en esta corrida

- **Codigo y contenedor · PASA.** `Dockerfile`, `compose.yml`, `servicio/main.py`
- **README tecnico · PASA.** `README.md`
- **Matrices de prueba y riesgo · PASA.** `docs/matriz_pruebas.md`, `docs/matriz-riesgos.md`
- **Ensayo de la demostración · PASA.** `ensayo_demo.py`, `docs/demo_respaldo.md`.
- **Guion de defensa · PASA.** `docs/defensa.md`.

### Alcance de la corrida de referencia

La corrida cubre el código, la instalación limpia, Docker y el ensayo
automatizado. La revisión humana del carácter ficticio del corpus quedó
fuera del verificador automático.
