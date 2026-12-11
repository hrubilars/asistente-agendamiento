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

## Comprobación manual en modo real

Fecha: 7 de diciembre de 2026.

Reabrí el índice de Chroma con cinco documentos y cinco fragmentos, sin
recalcular embeddings. La API y el frontend quedaron en estado
`Healthy` y `/api/salud`, consultado a través de Nginx, devolvió
`{"estado":"ok","modo_rag":"real"}`. Envié las preguntas desde la
interfaz React.

| Consulta | Resultado observado |
|---|---|
| Precio y duración de la sesión familiar | Pasó. Informó $55.000 CLP y 60 minutos, con cita a `docs/corpus/sesion-familiar.md`. |
| Comparación entre sesión familiar y retrato profesional | Pasó tras reintentar. Informó $55.000 CLP y 60 minutos para la sesión familiar, y $35.000 CLP y 45 minutos para el retrato. Citó ambos documentos. Hubo un HTTP 500 antes del resultado exitoso. |
| Dirección exacta del estudio | Pasó. Indicó que faltaba información en los documentos y no mostró fuentes citadas. |

En la consulta comparativa, la traza fallida
`trace-a8e360fbaaf84652a4d0baef97808310` muestra dos fragmentos
recuperados, generación finalizada y consumo registrado antes del
`ValueError`. La traza exitosa `trace-d01845ff1d754558a43b1beb9566caca`
tiene la misma huella de pregunta y registra dos fuentes citadas en
5,66 segundos. El error queda acotado al procesamiento posterior a
la generación. La traza disponible no identifica su causa exacta.

Esta comprobación cubre las consultas documentales desde el navegador.
Queda pendiente la validación del flujo de reserva.

## Seguimiento de una consulta desde el navegador

El 9 de diciembre de 2026 probé el criterio CA-08 de la ficha funcional
en modo simulado, con la versión `eb985d1`.

| Prueba | Resultado observado |
|---|---|
| Pregunté por el precio del retrato profesional y, en la misma pestaña, escribí «¿Y cuánto dura?». | Respondió que el retrato cuesta $35.000 CLP y dura 45 minutos. Citó `docs/corpus/retrato-profesional.md`. |
| Recargué la página y volví a escribir «¿Y cuánto dura?» como primera pregunta. | Respondió «¿Por cuál servicio estás consultando?» y dejó vacía la lista de fuentes. |

Ese mismo día repetí la prueba desde el navegador en modo real, con la
versión `c9bd010`. En la conversación sobre el retrato profesional,
pregunté «¿Y cuánto dura?». El asistente respondió «El retrato profesional
dura 45 minutos [1].» y citó `docs/corpus/retrato-profesional.md`.

Después recargué la página y escribí «y cuanto dura?» como primera
pregunta. El asistente pidió que identificara el servicio y mostró la
respuesta sin fuentes. La sesión nueva había empezado sin el referente
de la anterior.

## Segundo perfil en modo simulado

El 9 de diciembre de 2026 inicié Compose con el perfil `profesor` y el
RAG simulado. Desde el navegador pregunté «¿Cuánto dura la clase
individual?». La respuesta indicó 60 minutos y $20.000 CLP, y citó
`docs/corpus/profesor/clase-individual.md`.

## Segundo perfil en modo real

El mismo día indexé los cinco documentos del profesor y reabrí el índice
desde el contenedor de la API. El verificador encontró cinco fragmentos,
todos con fuentes en `docs/corpus/profesor/`, sin recalcular embeddings.

Con el perfil `profesor` en modo real, pregunté desde el navegador
«¿Cuánto dura la clase individual?». El asistente respondió «La clase
individual dura 60 minutos [1].» y citó
`docs/corpus/profesor/clase-individual.md`.

## Persistencia de una solicitud tras reiniciar la API

El 9 de diciembre de 2026, con el perfil profesor y el RAG simulado,
solicité una Clase individual para el 10 de diciembre a las 10:00
desde la API publicada por Nginx. FastAPI respondió HTTP 201 y devolvió
el identificador `fa2c9015e9204e9e938dd8c2b3699ef8` con estado
`pendiente`.

Reinicié la API con `docker compose restart api` y consulté el mismo
identificador. La respuesta fue HTTP 200 y conservó el servicio, la
fecha, la hora y el estado pendiente. Esta prueba cubre CA-04 en el
commit `d810775`.

## Decisión del profesional y disponibilidad

El 9 de diciembre de 2026 probé el commit `a0cf716` en Docker con el
perfil profesor y el RAG simulado.

- **CA-07.** Intenté aprobar la solicitud de las 10:00 sin la clave.
  La API respondió HTTP 403 y la consulta posterior devolvió el estado
  `pendiente`.
- **CA-03.** Aprobé la solicitud con la clave del profesional. La API
  respondió HTTP 200 con estado `confirmada`. Al consultar el 10 de
  diciembre, el cupo de las 10:00 había desaparecido.
- **CA-06.** Reinicié la API y comprobé que la solicitud de las 10:00
  seguía confirmada. Para probar el rechazo agregué un cupo de prueba
  a las 12:00 en SQLite y creé una segunda solicitud. Después de
  rechazarla, la consulta devolvió HTTP 200 con estado `rechazada`
  y la agenda siguió mostrando las 12:00 como disponibles.

## Validación de solicitudes y concurrencia — CA-05 y CA-13

El 10 de diciembre de 2026, Héctor ejecutó:

```bash
python -m pytest -q tests/test_agenda.py
```

Resultado reportado: **14 casos aprobados**. Cuatro casos quitaron
por separado el servicio, la fecha, la hora o el contacto; la API
devolvió HTTP 422, identificó el campo faltante y no guardó solicitudes.
Los otros diez casos cubrieron decisiones repetidas, intentos sin
autorización y aprobaciones concurrentes para un mismo horario. En la
concurrencia, una solicitud quedó confirmada y la otra siguió pendiente.

Pytest mostró 14 advertencias de deprecación en dependencias externas
(`langsmith` y Chroma); no afectaron el resultado de las pruebas.

## Agenda desde el chat

El 9 de diciembre de 2026 probé el commit `d774874` en Docker con el
perfil profesor en modo simulado. Desde el chat consulté la disponibilidad
de Clase individual para el 10 de diciembre. El asistente mostró el cupo
libre de las 12:00 y omitió el de las 10:00, reservado en la prueba anterior.

Luego pedí el cupo de las 12:00 con un contacto ficticio. El chat devolvió
el identificador `e297f4243d734d998d79a13b8aff4568` y el estado
`pendiente de confirmación del profesional`.

## Latencia y revisión documental en modo real

El 9 de diciembre de 2026 ejecuté `python medir_gate3.py` con el perfil
fotografía en modo real y la API ya iniciada. Revisé las diez respuestas
contra el banco `casos_recuperacion.py` y los documentos citados.

| Caso | Segundos | HTTP | Revisión manual |
|---|---:|---:|---|
| 01 | 2,413 | 200 | Correcta. Sesión familiar a $55.000 CLP, con su ficha. |
| 02 | 2,816 | 200 | Correcta. Sesión familiar presencial de 60 minutos, con su ficha. |
| 03 | 4,764 | 200 | Correcta. Retrato profesional a $35.000 CLP, con su ficha. |
| 04 | 1,369 | 200 | Correcta. Aviso de cancelación con 24 horas de anticipación, con la política. |
| 05 | 3,547 | 200 | Correcta. Gestión directa con el profesional, con la política de cancelación. |
| 06 | 9,677 | 200 | Correcta. Pago coordinado directamente con el profesional, con la política de pago. |
| 07 | 1,114 | 200 | Respaldada por la guía de agendamiento indexada. Indica contactar al profesional y esperar su confirmación. La guía aún describe el flujo anterior a la agenda del chat. |
| 08 | 2,568 | 200 | Brecha. El banco esperaba una orientación con cita a la guía de agendamiento. Se obtuvo una abstención sin fuentes. |
| 09 | 4,436 | 200 | Correcta. Compara precios y duraciones de ambos servicios y cita sus dos fichas. |
| 10 | 3,148 | 200 | Correcta. Se abstuvo, sin fuentes, ante una pregunta por una dirección que no figura en el corpus. |

**CA-09:** nueve respuestas válidas en menos de 60 segundos. Las diez
peticiones devolvieron HTTP 200 y la más lenta tardó 9,677 segundos.

**CA-10:** ocho de nueve respuestas con fuente esperada estuvieron
respaldadas por el corpus evaluado. La consulta sin información produjo
la abstención esperada. El caso 07 acredita fidelidad al documento
indexado. Queda actualizar esa guía para explicar la agenda actual,
reindexar y repetir la evaluación de la versión de entrega.

### Repetición con la guía de agenda actualizada

Repetí el banco en modo real con fotografía, tras actualizar y verificar
los cinco fragmentos del índice. La actualización conservó cuatro
fragmentos, incorporó uno y retiró la versión anterior de la guía.

| Caso | Segundos | HTTP | Revisión |
|---|---:|---:|---|
| 01 | 4,690 | 200 | Precio de la sesión familiar con su ficha. |
| 02 | 9,021 | 200 | Modalidad y duración de la sesión familiar con su ficha. |
| 03 | 3,069 | 200 | Precio del retrato profesional con su ficha. |
| 04 | 1,923 | 200 | Plazo de cancelación con su política. |
| 05 | 1,037 | 200 | Responsable de la cancelación con su política. |
| 06 | 3,249 | 200 | Coordinación del pago con su política. |
| 07 | 7,370 | 200 | Explicó que el profesional debe aprobar la solicitud y citó la guía vigente. |
| 08 | 3,159 | 200 | Abstención; faltó orientar al cliente con la guía. |
| 09 | 1,897 | 200 | Abstención; faltó comparar los dos servicios con sus fichas. |
| 10 | 1,379 | 200 | Abstención esperada ante una dirección ausente del corpus. |

Las diez peticiones terminaron bajo 60 segundos. Ocho respuestas fueron
válidas, incluida la abstención esperada: CA-09 requiere nueve. Siete
de las nueve respuestas con fuente esperada cumplieron: CA-10 requiere
ocho y la abstención del caso 10. El caso 07 quedó corregido; los casos
08 y 09 quedan pendientes de diagnóstico.

### Repetición tras precisar las instrucciones de respuesta

Con el commit `fa742e6` repetí el banco en modo real. Las diez consultas
devolvieron HTTP 200.

| Caso | Segundos | Revisión |
|---|---:|---|
| 01 | 10,791 | Precio correcto y citado de la sesión familiar. Incluyó además el precio del retrato, respaldado por su ficha. |
| 02 | 1,866 | Modalidad y duración correctas, con la ficha familiar. |
| 03 | 1,440 | Precio correcto y citado del retrato. Incluyó además el precio de la sesión familiar, respaldado por su ficha. |
| 04 | 1,107 | Plazo de cancelación correcto, con su política. |
| 05 | 2,065 | Responsable de la cancelación correcto, con su política. |
| 06 | 1,039 | Coordinación del pago correcta, con su política. |
| 07 | 1,777 | Requirió aprobación del profesional y citó la guía vigente. |
| 08 | 1,090 | Explicó cómo solicitar una hora y que queda pendiente. Citó la guía y no afirmó haber registrado una reserva. |
| 09 | 1,043 | Dio los dos precios y duraciones con sus fichas. La diferencia se puede inferir, pero no indicó explícitamente cuál era más barato. Se cuenta como parcial. |
| 10 | 1,123 | Abstención correcta, sin fuentes. |

**CA-09:** nueve respuestas completas en menos de 60 segundos.
**CA-10:** ocho de nueve respuestas con fuente esperada cumplieron,
más la abstención correcta del caso 10. Ambos criterios alcanzaron
su umbral incluso contando el caso 09 como parcial.

### Privacidad, trazabilidad y consumo

Con el commit `6786c41`, ejecuté diez consultas del banco con el perfil
fotografía en modo real y cinco solicitudes con el perfil profesor en
modo simulado. Las cinco solicitudes usaron contactos ficticios y
devolvieron HTTP 201, con estado pendiente. Revisé el archivo operativo
`logs/rag.jsonl` que comparten ambos perfiles en Docker.

| Comprobación | Resultado |
|---|---|
| Consultas con una traza propia y un evento de cierre | 10 de 10 |
| Solicitudes con una traza propia y un único cierre pendiente | 5 de 5 |
| Generaciones finalizadas y registros de consumo | 10 y 10 |
| Registros de consumo con campos de tokens y costo estimado | 10 de 10 |
| Contactos ficticios, claves configuradas, preguntas completas y documentos completos encontrados | 0 en cada categoría |

La muestra respalda CA-11 y CA-14. La revisión de privacidad buscó
coincidencias con los cinco contactos de prueba, las claves configuradas
en el contenedor de revisión, las diez preguntas del banco y los
documentos del corpus.

## Instalación limpia con Docker — CA-12

El 10 de diciembre de 2026 se probó el commit `16a7079` desde un clon
nuevo de `main`, con `.env` copiado de la plantilla y el proyecto
Compose `asistente-ca12` en modo simulado. Compose creó la red y los
volúmenes internos del ensayo. El volumen externo del índice ya existía
y el modo simulado no lo consultó.

- Las dos imágenes se construyeron y ambos contenedores quedaron saludables.
- `GET /api/salud` devolvió HTTP 200, estado `ok` y modo `simulado`.
- `POST /api/consultas` devolvió HTTP 200. La respuesta indicó que la
  sesión familiar cuesta $55.000 CLP y citó `docs/corpus/sesion-familiar.md`.

El ensayo cumple CA-12 para el modo simulado. El proyecto Compose del
ensayo se detuvo al finalizar.

## Validación de cierre de main

El 10 de diciembre de 2026 se ejecutaron estas comprobaciones sobre
`f560b31`:

| Comando | Resultado |
|---|---|
| `python -m pytest -q` | 198 pruebas aprobadas y 17 advertencias. |
| `python probar_en_frio.py` | 5 de 5 pasos desde un clon temporal, con API local en modo simulado. |
| `python ejecutar_matriz.py` | 10 de 10 escenarios cumplidos. |

El ensayo Docker de CA-12 corresponde a `16a7079`, según el registro
anterior. A-07 permanece como referencia del curso en LIM-04, sin
resultado experimental propio.

## Consulta y observabilidad en Docker — R5 y R12

El 10 de diciembre de 2026, con el perfil de fotografía, Compose en modo
simulado y `REGISTRO_DEMO=1`, se consultó el precio de la sesión familiar
a través de Nginx. La API devolvió HTTP 200, $55.000 CLP y la fuente
`docs/corpus/sesion-familiar.md`. La respuesta no incluyó las marcas del
contexto del prompt.

Para la traza `trace-dbe41ccefbb74ab69b7a0ef80529fa52` se comprobó:

| Archivo | Evidencia |
|---|---|
| `logs/consultas_demo.jsonl` | Una línea resumen con fecha, pregunta ficticia, resultado, tiempos por etapa y campos de consumo. |
| `logs/rag.jsonl` | El evento de cierre usa la misma traza, incluye métricas y registra la pregunta por su huella. En los eventos de la traza no aparece el texto de la pregunta. |

La recuperación tomó 0,43 ms, el armado del prompt 21,26 ms y la
generación simulada 0,27 ms. El total fue de 24,48 ms. Los campos de
tokens y costo fueron `null` porque el modelo simulado no reporta
consumo. Esta corrida comprueba el formato del registro y la separación
entre la evidencia de demostración y el log operativo.

## Reindexación, búsqueda y revisión de secretos — R6 y R10

Sobre `e098c60`, se ejecutó dos veces `indexar_corpus.py actualizar`
en Docker con el perfil de fotografía y el mismo corpus. Ambas corridas
informaron cinco documentos, cinco fragmentos conservados, cero embeddings
nuevos y cero fragmentos retirados.

La búsqueda real de «¿Cuánto cuesta la sesión familiar?» con `k=2`
recuperó primero `docs/corpus/sesion-familiar.md`, que indica $55.000 CLP
y 60 minutos, y luego `docs/corpus/retrato-profesional.md`.
El comando mostró el contenido de los fragmentos y su mapa de citas.

Para R10 se revisaron los 192 commits alcanzables desde `e098c60` y
425 versiones únicas de archivos. Se buscaron rutas de configuración
privada y patrones de claves de Google, GitHub, OpenAI, AWS y claves
privadas. No aparecieron rutas sensibles ni coincidencias con esos
formatos. La única asignación de configuración señalada correspondía a
un marcador del README. El resultado se limita a los patrones revisados.

## Validación de la entrega en modo real — R1 y R12

En `9ef0e1c`, el ensayo local desde un clon limpio completó los cinco
pasos. Se comprobó además en Docker que `/api/salud` informaba modo
real y que `/api/consultas` devolvía HTTP 200 con el precio de la sesión
familiar ($55.000 CLP) y su fuente. La respuesta incluyó también el
precio y la fuente del retrato profesional.

El evento `consulta_finalizada` de la traza
`trace-6c944431a6f94af592deec3fc7381350` registró dos fragmentos
recuperados, dos fuentes citadas, 288 tokens de entrada, 30 de salida y
un costo estimado de generación de USD 0,0001614. La recuperación tomó
1169,63 ms, el armado del prompt 16,03 ms y la generación 2232,31 ms,
con un total de 3420,74 ms. La pregunta quedó identificada por su huella.
La evidencia con el texto ficticio completo corresponde al registro de
demostración en modo simulado.

## Regresión y casos de borde del selector de profesionales

La revisión se hizo sobre `30dea12` en `gate-3`, con los dos perfiles
en Docker en modo simulado y acceso por Nginx. En el navegador se abrió
Fotografía, se consultó el precio de la sesión familiar y luego se abrió
Profesor particular para consultar la duración de la clase individual.
Cada chat devolvió su propia ficha. Al volver a Fotografía se conservó
la primera conversación sin mostrar los mensajes del profesor.

| Comprobación | Resultado |
|---|---|
| Suite Python | 213 aprobadas, 17 advertencias, 0 fallos. |
| Casos HTTP de borde | 60 de 60, 30 por perfil. Incluyeron Swagger y OpenAPI, JSON inválido, longitudes 2/3/500/501, sesiones vacías y de 128/129 caracteres, fechas y horas inválidas, errores 404/405, abstención y consultas por servicios del otro perfil. |
| Consultas intercaladas | 32 de 32. Dieciséis conversaciones con una pregunta inicial y una de seguimiento, repartidas entre los dos perfiles. Cada respuesta conservó la fuente esperada. |
| Regresión de la ruta original | `python verificar_ejecucion.py`: 5 de 5 comprobaciones y 14 de 14 escenarios en dos corridas. |
| Frontend | Compilación y lint aprobados. |

### Hallazgo y corrección del límite de texto

Una pregunta de 251 emojis era rechazada por el cliente JavaScript y
aceptada por la API con HTTP 200. El navegador contaba unidades UTF-16
y FastAPI contaba puntos de código. El formulario y el cliente usan
ahora el mismo contador después de quitar espacios exteriores. Al
superar el límite, el formulario informa cuánto texto se ingresó y
deshabilita el envío hasta que la pregunta se acorte.

La regresión se puede repetir con
`node --test frontend/tests/longitud-pregunta.test.js`. Las tres pruebas
comprueban el conteo, los bordes con letras y emojis, y que el cliente
envía 251 emojis pero rechaza 501 antes de llamar a la API.

Tras reconstruir Docker, se comprobó en el chat de Fotografía que 251
emojis se cuentan como 251 y se envían. El asistente se abstuvo, como
era esperable para una consulta compuesta solo por emojis. Con 501,
el formulario mostró el aviso para acortar la pregunta y deshabilitó
el botón Consultar.

La corrida de dos perfiles no usó Gemini. La ejecución simultánea con
ambos índices reales queda fuera del alcance de esta evidencia.
