# Asistente de atención y agendamiento

Proyecto en Python de un asistente para profesionales independientes.

La versión RAG consulta documentos propios sobre servicios y políticas,
recupera fragmentos relevantes y genera respuestas con fuentes citadas.
Incluye medición de tiempos y consumo, logging estructurado, filtrado
de documentos sospechosos y aprobación humana de versiones del prompt.

La demostración usa dos perfiles, fotografía y profesor particular,
con servicios, precios y horarios ficticios. Los horarios y las solicitudes
se guardan en SQLite. El profesional puede aprobar o rechazar una solicitud
con su clave.

La [ficha de diseño funcional](docs/ficha_diseno_funcional.md) define el
alcance y los criterios del proyecto. La [decisión de arquitectura](docs/decision-arquitectura.md),
el [diagrama](docs/arquitectura.md), la [matriz de pruebas](docs/matriz_pruebas.md),
la [matriz de riesgos](docs/matriz-riesgos.md) y el
[registro de ejecución](docs/registro_ejecucion.md) documentan sus decisiones,
límites y evidencias.

## Entrega Gate 3

- [Informe de preentrega y su alcance](docs/gate3.md)
- [Presentación ejecutiva (PDF)](docs/presentacion_gate3.pdf)
- [Guion de defensa](docs/defensa.md)
- [Respaldo de la demostración](docs/demo_respaldo.md)
- [Evidencia de los requisitos](#evidencia-de-los-requisitos-del-proyecto)

## Guía para revisar una instalación limpia

Esta guía resume lo que necesita una persona que recibe el repositorio. Los
comandos detallados y las diferencias entre Docker y la ejecución local están
en las secciones enlazadas.

### Descripción

El proyecto responde consultas sobre servicios y permite gestionar solicitudes
de agenda. La sección [Instalación con Docker Compose](#gate-3--instalación-y-arranque-con-docker-compose)
describe la versión principal.

### Requisitos

Para Docker: Git, Docker Compose, internet y el puerto local 8088 disponible.
Para ejecutar las herramientas Python fuera de Docker, se requiere Python 3.14.8.

### Instalación

Clona el repositorio y sigue [Configuración](#2-configuración) y
[Construcción y preparación del índice](#3-construcción-y-preparación-del-índice).
La sección [Instalación en macOS o Linux](#instalación-en-macos-o-linux)
explica la modalidad local.

### Configuración

Copia `.env.example` a `.env` y configura el perfil y las claves que vayas a
usar. No compartas ni agregues `.env` al repositorio.

### Inicio

Para el uso habitual, sigue [Arranque y uso](#4-arranque-y-uso). Para una
comprobación sin llamadas al modelo, consulta [Modo simulado](#modo-simulado).

### Verificación

Comprueba la salud en `http://localhost:8088/api/salud` y sigue las consultas
de ejemplo de [Verificación y límites](#6-verificación-y-límites).

### Pruebas

Desde la raíz, ejecuta `python verificar_readme.py`,
`python contar_friccion.py --readme README.md`, `pytest -q`,
`python ejecutar_matriz.py`, `python verificar_mitigaciones.py` y
`python verificar_decisiones.py`. Para revisar la instalación desde un clon
con un entorno nuevo, guarda primero los cambios en un commit y ejecuta
`python probar_en_frio.py`; sigue la guía local en una carpeta temporal, ejecuta las pruebas, inicia
la API en modo simulado y comprueba salud y consulta. Los alcances están en
[Verificación y límites](#6-verificación-y-límites) y en los documentos de
[evaluación](docs/evaluaciones/).

### Decisiones técnicas

Las decisiones vigentes y sus alternativas están resumidas en
[Decisiones técnicas](#decisiones-técnicas) y desarrolladas en
[`docs/decisiones.md`](docs/decisiones.md).

### Estructura

La API está en `servicio/`, la interfaz en `frontend/`, los documentos RAG en
`docs/corpus/`, la configuración de Compose en `compose.yml` y las pruebas en
`tests/`.

### Limitaciones

Las limitaciones conocidas, sus efectos y decisiones asociadas están en
[Limitaciones conocidas](#limitaciones-conocidas) y
[`docs/limitaciones.md`](docs/limitaciones.md).

### Problemas frecuentes

Si el puerto 8088 está ocupado, libera ese puerto antes de iniciar Compose. Si
la API no está saludable, revisa `docker compose logs --tail 60 api api-profesor frontend`.
Si la consulta no encuentra información, confirma el perfil activo y que el
índice corresponda al corpus configurado.


## Instalación local en modo simulado

Desde la raíz de un clon nuevo, usa el entorno de desarrollo. Localmente se
ha usado Python 3.14.8. La imagen de Docker usa Python 3.14.10.
Para el ensayo local, deja libre el puerto 8001.

<!-- frio:instalacion -->
```bash
python -m venv .venv
python -m pip install -r requirements-dev.txt
```

Después de crear el entorno y antes de instalar, actívalo con
`source .venv/bin/activate` en macOS o Linux, o con
`.venv\Scripts\Activate.ps1` en PowerShell. El ensayo automático selecciona
directamente el Python del entorno nuevo.

<!-- frio:pruebas -->
```bash
python -m pytest -q
```

Antes de iniciar, exporta `RAG_MODO=simulado` y
`PERFIL_PROFESIONAL=fotografia`. En PowerShell usa
`$env:RAG_MODO = "simulado"` y `$env:PERFIL_PROFESIONAL = "fotografia"`.
El modo simulado no requiere clave ni índice externo.

<!-- frio:arranque -->
```bash
python -m uvicorn servicio.main:app --host 127.0.0.1 --port 8001
```

Abre http://127.0.0.1:8001/salud y comprueba el estado y el modo.
Desde http://127.0.0.1:8001/docs pregunta cuánto cuesta la sesión familiar
en `POST /consultas`. La respuesta debe indicar $55.000 y citar
`docs/corpus/sesion-familiar.md`. Detén el servidor con Ctrl+C.

## Gate 3 · Instalación y arranque con Docker Compose

### 1. Requisitos

- Git.
- Docker con Docker Compose.
- Conexión a internet.
- Para el modo real, una clave de Gemini con acceso y cuota para los modelos utilizados.
- Puerto local 8088 disponible.

Para esta modalidad no es necesario instalar Python ni Node en el equipo:
las dependencias se instalan al construir las imágenes.

La fotografía es el caso de demostración de una aplicación orientada
a profesionales independientes.

### 2. Configuración

Ejecuta estos comandos desde una carpeta donde quieras guardar el clon,
fuera de cualquier copia existente del proyecto:

```bash
git clone --branch gate-3 https://github.com/hrubilars/asistente-agendamiento.git
cd asistente-agendamiento
```

Crear la configuración local, solo si todavía no existe:

```bash
cp .env.example .env
```

Para el modo simulado, deja `GEMINI_API_KEY` vacía. Para el modo real,
complétala con una clave válida. No publiques `.env` ni lo incluyas en capturas.

Los servicios `api` y `api-profesor` leen `.env` al arrancar. El frontend
solo recibe el perfil principal como parámetro de compilación.

Validar Compose sin imprimir la configuración:

```bash
docker compose config --quiet
```

### Modo simulado

Este modo permite revisar la interfaz y el flujo básico sin una clave de
Gemini ni llamadas al proveedor. Crea el volumen requerido y levanta los
servicios con la configuración de pruebas:

```bash
docker volume create asistente-agendamiento-indice
PERFIL_PROFESIONAL=fotografia docker compose -f compose.yml -f compose.pruebas.yml up -d --build --wait --wait-timeout 180
```

Comprueba el estado de la API:

```bash
curl -fsS http://localhost:8088/api/salud
```

La respuesta esperada indica `"modo_rag":"simulado"`. Abre
http://localhost:8088 y pregunta cuánto cuesta y cuánto dura la sesión
familiar. Para detener los servicios, ejecuta `docker compose down`.

### 3. Construcción y preparación del índice

Construir las imágenes:

```bash
docker compose build
```

Crear el volumen externo del índice:

```bash
docker volume create asistente-agendamiento-indice
```

Este comando crea el volumen si no existe y conserva el existente.

Solo en la primera instalación, cuando el volumen todavía no contiene
un índice, ejecutar:

```bash
docker compose run --rm --no-deps api python indexar_corpus.py indexar
```

La indexación realiza llamadas al proveedor para generar embeddings.

Con los servicios detenidos, comprobar el índice mediante un contenedor
temporal:

```bash
docker compose run --rm --no-deps api python indexar_corpus.py verificar
```

La verificación reabre el índice y comprueba su correspondencia con el
corpus sin recalcular embeddings. Si ya existe un índice válido,
utilizar esta verificación y omitir la indexación inicial.

#### Arranque y comprobación

Iniciar ambos servicios y esperar sus comprobaciones de salud:

```bash
docker compose up -d --wait --wait-timeout 180
```

Comprobar su estado:

```bash
docker compose ps
```

Abrir la interfaz:

http://localhost:8088

Consultas de comprobación:

- ¿Cuánto cuesta la sesión familiar y cuánto dura?
- ¿Cuál es la dirección exacta del estudio?

La primera debe responder con precio, duración y fuente citada.
La segunda debe indicar que no hay información suficiente.

Las consultas documentales utilizan Gemini y pueden consumir cuota.

### Ensayo de instalación limpia

Para comprobar las instrucciones, puedes partir de un clon limpio en un
equipo con Docker, internet, el puerto 8088 libre y una clave de Gemini
configurada según la sección 2. Si el índice no existe en ese equipo,
créalo como indica la sección 3.

Después de construir y levantar los servicios, comprueba la salud de la API:

```bash
curl -fsS http://localhost:8088/api/salud
```

El resultado esperado es HTTP 200 y un JSON con `"estado":"ok"` y
`"modo_rag":"real"`. Esta comprobación sirve para validar el README y la
instalación; no requiere una revisión por otra persona.

### 5. Servicios, persistencia y diagnóstico

| Elemento | Función |
|---|---|
| `frontend` | Sirve React y dirige `/api/` a `api` y `/api-profesor/` a `api-profesor`. |
| `api` | Ejecuta FastAPI con el perfil principal, fotografía por defecto. |
| `api-profesor` | Reutiliza la imagen de FastAPI con el perfil profesor fijo. |
| Volumen `indice` | Guarda los índices de Chroma en rutas por perfil. |
| Volúmenes `registros` y `registros-profesor` | Guardan los logs de cada instancia por separado. |
| Volumen `configuracion` | Guarda la configuración local y el archivo SQLite de agenda de cada perfil. |

El navegador accede al puerto 8088. La API utiliza el puerto 8000
dentro de la red de Compose y no publica un puerto propio en el equipo.

El frontend espera a que ambas instancias superen su HEALTHCHECK antes de arrancar.
La salud de la API comprueba el servidor HTTP; no garantiza que
Gemini y el índice estén disponibles.

Consultar los registros:

```bash
docker compose logs --tail 60 api api-profesor frontend
```

Detener y retirar los contenedores y la red de Compose:

```bash
docker compose down
```

Este comando conserva los volúmenes. Evitar `docker compose down -v`
si se desea conservar los registros y la configuración administrados
por Compose.

Los volúmenes de registros y configuración no importan automáticamente
los archivos equivalentes del equipo anfitrión.

### Elegir el profesional de la demostración

Con `PERFIL_PROFESIONAL=fotografia` (valor inicial), la portada permite
[elegir entre los dos profesionales](#elegir-un-profesional-desde-el-inicio).
Para probar el profesor en la ruta principal `/api`, selecciona
`PERFIL_PROFESIONAL=profesor` y vuelve a construir el frontend con Compose.

Para probar el segundo perfil sin llamadas a Gemini, configura
`PERFIL_PROFESIONAL=profesor` y ejecuta:

```bash
docker compose -f compose.yml -f compose.pruebas.yml up -d --build --wait
```

Abre una conversación nueva y pregunta «¿Cuánto dura la clase individual?».
La respuesta debe indicar 60 minutos y citar
`docs/corpus/profesor/clase-individual.md`. Para volver al perfil anterior,
selecciona `fotografia` en el archivo y repite el comando.

En modo real, prepara el índice una vez por perfil con
`docker compose run --rm --no-deps api python indexar_corpus.py indexar`.
Esta operación consume embeddings. Si el índice ya existe, usa
`verificar` para revisarlo. El profesor guarda su colección dentro de
`vectorstore/profesor/` en el volumen persistente.

### 6. Verificación y límites

Se comprobó el arranque de ambos servicios en estado `healthy`.
La imagen del backend utiliza un usuario sin privilegios y el
frontend se ejecuta con el usuario `nginx`.

La interfaz permite enviar consultas y mostrar respuestas y documentos
citados. La página envía el mismo `session_id` en cada consulta para
que la API recuerde el servicio mencionado. Al recargar la página
o abrir otra pestaña se inicia una conversación nueva.

Desde el chat también se pueden consultar horarios y registrar solicitudes
pendientes. Sigue los formatos de la sección [Uso de la agenda](#uso-de-la-agenda).

La captura de `docker compose ps` acredita el estado de los contenedores.
El [registro de ejecución](docs/registro_ejecucion.md) documenta 14
escenarios aprobados a través de Nginx con el RAG simulado y tres
consultas manuales desde la interfaz con Chroma y Gemini activos en
Compose. La consulta comparativa pasó después de un error HTTP 500.

## API HTTP — Bloque 35

El asistente permite realizar consultas documentales mediante FastAPI.
Está orientado a profesionales independientes; la fotografía es el
caso de demostración actual.

La [referencia de la API](docs/api.md) documenta las rutas de consultas y
agenda, sus parámetros, formatos de respuesta y códigos de error.

### Preparación

Desde la raíz del proyecto, activa el entorno virtual e instala
las dependencias:

```bash
source venv/bin/activate
python -m pip install -r requirements.txt
```

Para realizar consultas documentales, configura GEMINI_API_KEY
en el archivo local .env y prepara el índice siguiendo las
instrucciones de indexación de este README.

### Iniciar el servidor

Ejecuta desde la raíz del proyecto:

```bash
python -m uvicorn servicio.main:app --reload --port 8000
```

La terminal permanece ocupada mientras el servidor está funcionando.
Para detenerlo, pulsa Control + C.

La opción --reload se utiliza durante el desarrollo.

### Endpoints disponibles

| Método | Ruta | Función |
|---|---|---|
| GET | /salud | Comprobar que la API responde. |
| POST | /consultas | Consultar los documentos del profesional. |
| GET | /disponibilidad | Consultar horarios por servicio y fecha. |
| POST | /solicitudes | Registrar una solicitud de hora. |
| GET | /solicitudes/{identificador} | Consultar el estado de una solicitud. |
| POST | /solicitudes/{identificador}/decision | Aprobar o rechazar una solicitud con la clave del profesional. |

Los contratos, ejemplos y errores están en la [referencia de la API](docs/api.md).

Documentación interactiva:

http://127.0.0.1:8000/docs

La [referencia de API con ejemplos observados](docs/api.md) incluye las
rutas documentales y de agenda. Para regenerarla con datos de prueba,
ejecuta desde la raíz del repositorio:

```bash
python generar_api_md.py
```

El generador utiliza FastAPI, el RAG simulado y una agenda temporal. No
necesita clave de Gemini y no cambia la agenda persistente del proyecto.

Esquema OpenAPI:

http://127.0.0.1:8000/openapi.json

El servidor y su documentación pueden iniciarse sin configurar
la clave ni abrir el índice. El modelo y el índice se preparan
cuando llega la primera consulta documental válida.

La respuesta de /salud comprueba únicamente el servidor HTTP;
no verifica la disponibilidad de Gemini ni la configuración del RAG.

### Ejemplo de consulta

En /docs, despliega POST /consultas, pulsa Try it out y envía:

```json
{
  "pregunta": "¿Cuánto cuesta la sesión familiar y cuánto dura?"
}
```

Respuesta de ejemplo; la redacción puede variar:

```json
{
  "respuesta": "La sesión familiar dura 60 minutos y cuesta $55.000 CLP [1].",
  "fuentes": [
    "docs/corpus/sesion-familiar.md"
  ]
}
```

Cuando los documentos no permiten responder:

```json
{
  "respuesta": "No tengo información suficiente en los documentos para responder.",
  "fuentes": []
}
```

Las consultas documentales realizan llamadas al proveedor.
Se reutilizan los controles y registros del RAG en logs/rag.jsonl.
Esta entrada no agrega automáticamente evidencias a
docs/evaluaciones/registros_latencia_costo.jsonl.

### Organización

- servicio/esquemas.py: modelos de entrada y salida.
- servicio/logica.py: conexión con el RAG y carga perezosa de recursos.
- servicio/main.py: aplicación FastAPI y endpoints.
- tests/test_api.py: pruebas de la capa HTTP con lógica simulada.

### Verificación

```bash
python -m pytest tests/test_api.py -v
```

El 30 de noviembre de 2026 se aprobaron cinco casos automatizados,
sin llamadas a Gemini: salud, documentación interactiva,
esquema OpenAPI, respuesta con fuentes y abstención.

También se comprobaron desde /docs dos consultas reales:
precio y duración de la sesión familiar, y una pregunta sobre
una dirección ausente del corpus.

### Uso de la agenda

Con el perfil `profesor` en una agenda nueva, escribe en el chat:

```text
Disponibilidad: Clase individual | 2026-12-10
```

Si la respuesta ofrece las 10:00, puedes enviar una solicitud con
un contacto ficticio:

```text
Solicitar hora: Clase individual | 2026-12-10 | 10:00 | demo@example.invalid
```

Guarda el identificador que responde el chat. En Docker, antepone `http://localhost:8088/api` a las rutas de esta
tabla para consultar y resolver la solicitud:

| Operación | Ruta de la API | Resultado |
|---|---|---|
| Consultar horarios | `GET /disponibilidad` con `servicio` y `fecha` | Horarios libres. |
| Registrar una solicitud | `POST /solicitudes` con servicio, fecha, hora y contacto | Identificador y estado `pendiente`. |
| Ver el estado | `GET /solicitudes/{identificador}` | Estado guardado, sin el contacto. |
| Tomar la decisión | `POST /solicitudes/{identificador}/decision` con `{"decision":"aprobar"}` o `{"decision":"rechazar"}` | Estado `confirmada` o `rechazada`. |

Para decidir, configura `CLAVE_PROFESIONAL` en tu `.env` local antes
de levantar la API y envía ese valor en el encabezado
`X-Clave-Profesional`. Mientras la solicitud esté pendiente o si se
rechaza, el horario queda libre. Al aprobarla, el horario desaparece de
la disponibilidad. Si el cupo ya está reservado, la API devuelve
HTTP 409.

Compose conserva la base de agenda del perfil en el volumen que monta
en `/app/.local`. Las pruebas de concurrencia están en
`tests/test_agenda.py` y la comprobación en Docker está en el
[registro de ejecución](docs/registro_ejecucion.md).

## Ejecutar el RAG — Gate 2

Todos los comandos se ejecutan desde la raíz del repositorio,
con el entorno virtual activo.

Primero completa la sección
[Instalación en macOS o Linux](#instalación-en-macos-o-linux):
clonar, crear el entorno, instalar requirements.txt y configurar
GEMINI_API_KEY en el archivo local .env.

Comprueba las dependencias:

```bash
python -m pip check
```

### 1. Crear el índice por primera vez

El corpus está en docs/corpus/. Contiene cinco documentos Markdown
con servicios y políticas del profesional de ejemplo.

```bash
python indexar_corpus.py indexar
```

Este comando calcula embeddings mediante Gemini y guarda el índice
en vectorstore/. Requiere conexión, clave válida y cuota disponible.

Se utiliza el modelo de embeddings models/gemini-embedding-001.
La colección de Chroma se llama fotografia.

La indexación inicial acepta una carpeta vacía. Si encuentra un índice
existente o archivos no reconocidos, se detiene para evitar
sobrescribirlos accidentalmente.

### 2. Verificar la persistencia

Ejecuta una segunda operación independiente:

```bash
python indexar_corpus.py verificar
```

Este modo reabre Chroma y compara los textos y fuentes guardados
con el corpus actual. No recalcula embeddings ni llama a Gemini.

Comprueba persistencia y correspondencia con los archivos;
no mide la calidad de la recuperación.

### 3. Aplicar cambios al corpus

Después de modificar un documento:

```bash
python indexar_corpus.py actualizar
python indexar_corpus.py verificar
```

La actualización conserva los fragmentos vigentes, genera embeddings
para los nuevos o modificados y retira los obsoletos.

Si no hay cambios, no genera embeddings nuevos.
No es necesario borrar vectorstore/ para actualizar el contenido.

### 4. Aprobar una versión del prompt

Las dos versiones iniciales están publicadas en
docs/prompts/versiones.json, con autor, fecha, nota y huella SHA-256.

Para revisar la propuesta de versión 2:

```bash
python grafo_supervision.py
```

El grafo se pausa y muestra la propuesta:

- Responder s aprueba y activa la versión propuesta.
- Responder n conserva la selección anterior.

La selección se guarda en .local/prompt_activo.json.
Esta carpeta está excluida de Git.

Para consultar la selección actual:

```bash
python -c "from prompt_activo import cargar_version_activa; v = cargar_version_activa(); print('Versión activa:', v['version'] if v else 'prompt base')"
```

En una instalación nueva, mientras no exista una selección aprobada,
se utiliza el prompt base.

El checkpoint del grafo vive en RAM y no sobrevive al cierre
del programa. La selección aprobada sí queda guardada localmente.
La aprobación no implementa autenticación ni gestión de roles.

registro_prompts.py creó el registro inicial y se niega
a sobrescribirlo. No es necesario ejecutarlo nuevamente para instalar.

### 5. Ejecutar una consulta completa con instrumentación

```bash
python registro_rag.py "¿Cuánto cuesta la sesión familiar y cuánto dura?" --k 2
```

Esta ejecución:

1. Convierte la pregunta en un embedding y recupera fragmentos.
2. Filtra documentos con patrones sospechosos.
3. Construye el contexto y las citas solo con los documentos aceptados.
4. Genera la respuesta usando el prompt seleccionado.
5. Valida que las citas correspondan al contexto.
6. Registra tiempos, tokens y costo estimado de generación.

El comando realiza llamadas reales a Gemini.
Si no queda contexto utilizable, se abstiene sin llamar
al modelo generativo; la búsqueda ya pudo consumir un embedding.

La respuesta del RAG es texto con citas, no el contrato JSON
de la versión inicial con catálogo.

La consola muestra un objeto JSON con la respuesta, fuentes,
trace_id, tiempos, consumo y conteos de documentos.

### 6. Revisar registros y evidencias

Los eventos operativos se guardan en:

```text
logs/rag.jsonl
```

Los eventos de una misma consulta comparten trace_id.
Se registran longitudes, huellas, conteos, tiempos y consumo,
sin copiar el texto de preguntas o documentos a esos eventos.

Para revisar los últimos eventos en macOS o Linux:

```bash
tail -n 12 logs/rag.jsonl
```

La carpeta logs/ está excluida de Git.

El comando también agrega una evidencia de evaluación en:

```text
docs/evaluaciones/registros_latencia_costo.jsonl
```

Ese archivo sí conserva la pregunta y la respuesta.
Para las evidencias publicadas se utilizan exclusivamente consultas
y datos de ejemplo.

El costo de generación es una estimación con las tarifas configuradas,
no necesariamente el importe facturado. El costo del embedding
se informa como desconocido; no está incluido en esa estimación.

### 7. Evaluar la recuperación

```bash
python evaluacion_recuperacion.py --k 2
```

Evalúa diez preguntas del corpus mediante búsqueda real.
Calcula precisión, exhaustividad y F1, y guarda un reporte nuevo
en docs/evaluaciones/.

Este comando genera embeddings de las preguntas, pero no llama
al modelo de chat para redactar respuestas.

El caso sin fuente esperada no tiene exhaustividad ni F1 definidos.
La evaluación actual requiere un fragmento por archivo;
si el corpus crece, deben revisarse las etiquetas del banco.

### 8. Ejecutar pruebas de seguridad y supervisión

```bash
python -m pytest test_consumo_rag.py test_seguridad_preguntas.py test_seguridad_rag.py test_integracion_seguridad_rag.py test_grafo_supervision.py test_prompt_activo.py -v
```

Resultado observado durante el desarrollo: 35 pruebas aprobadas.

Estas pruebas utilizan documentos y modelos simulados, sin llamadas
a Gemini. Comprueban:

- Validación de preguntas antes de recuperar o generar.
- Filtrado de documentos sospechosos.
- Reconstrucción y validación de citas.
- Abstención cuando no queda contexto utilizable.
- Registro del consumo antes de validar la respuesta generada.
- Pausa, aprobación y rechazo de versiones del prompt.
- Selección del prompt utilizado por el RAG.

### 9. Ejecutar el agente documental con memoria

Requiere el índice creado y la configuración local indicada anteriormente.

```bash
python agente_documental.py
```

El agente utiliza la herramienta consultar_documentos para consultar
el RAG. Mantiene el historial de la conversación y puede interpretar
preguntas de seguimiento.

Ejemplo, sin cerrar el programa entre preguntas:

1. ¿Cuánto cuesta la sesión familiar?
2. ¿Y cuánto dura esa sesión?
3. ¿Cuál es la dirección exacta del estudio?

Las dos primeras respuestas deben incluir citas y sus fuentes.
La tercera debe indicar que los documentos no contienen información
suficiente.

Para terminar, escribe /salir.

La herramienta devuelve directamente la respuesta del RAG, sus fuentes
y el trace_id, sin una reescritura posterior del agente.

Los eventos del RAG se guardan en logs/rag.jsonl. Esta entrada no
agrega automáticamente registros a
docs/evaluaciones/registros_latencia_costo.jsonl.

#### Memoria y límites

- Cada session_id mantiene un historial independiente.
- La memoria permanece únicamente durante la ejecución del programa.
- El aislamiento entre sesiones se verificó con pruebas automatizadas.
- Los tiempos y costos registrados corresponden al RAG; no incluyen
  las llamadas adicionales del planificador del agente.
- La estimación de generación tampoco incluye el costo de embeddings.
- La aplicación no consulta disponibilidad ni gestiona reservas.

#### Verificación

```bash
python -m pytest test_agente_documental.py test_herramienta_documental.py -v
```

Resultado observado: nueve pruebas aprobadas, sin llamadas a Gemini.

También se verificó una conversación real con consulta de precio,
seguimiento sobre duración y abstención ante una dirección desconocida.

Consultar la [evidencia del agente documental](docs/evaluaciones/agente-documental.md).

### Documentación y límites

- [Decisión de personalización](decision_personalizacion.md)
- [Matriz de riesgos](docs/matriz-riesgos.md)
- [Evidencia del Core 28](docs/evaluaciones/revision-core28.md)
- [Verificación del logging](docs/evaluaciones/revision-logging-rag.md)
- [Evidencia del Core 32](docs/evaluaciones/revision-core32.md)

El filtro por patrones es una defensa parcial.
La validación de citas comprueba que las referencias existan;
no garantiza que respalden todas las afirmaciones.

Los reintentos del cliente HTTP de la versión inicial no se aplican
automáticamente al RAG: sus modelos de chat están configurados
con max_retries=0.

El 25 de noviembre de 2026 se completó el ensayo de instalación
limpia del Gate 2 sobre el commit 3d24f7b: instalación, 18 pruebas,
indexación, reapertura, actualización sin cambios, aprobación
del prompt y consulta real con citas y logs.

Consultar la [verificación del ensayo](docs/verificacion-instalacion-gate2.md).

## Funcionalidades del asistente con catálogo JSON

- Consultar servicios, precios y duración.
- Orientar solicitudes incompletas.
- Separar las instrucciones del sistema del mensaje del usuario.
- Solicitar respuestas JSON y validar claves, tipos y restricciones.
- Mostrar el tiempo total de consulta mediante el cliente modular.
- Estimar el costo de cada operación y acumularlo durante la sesión.
- Mostrar latencia y costo estimado mediante el módulo del Gate 1.
- Reintentar fallos temporales con backoff exponencial y jitter.
- Informar errores de conexión, tiempo de espera y errores HTTP.
- Comparar modelos y ejecutar pruebas de consistencia.

## Límites

La aplicación no consulta disponibilidad real, no confirma reservas
y no registra ni envía solicitudes al profesional.

La reserva requiere contacto directo y confirmación del profesional.

## Requisitos

- Python 3.14.8, utilizado durante el desarrollo y en el ensayo
  de instalación del Gate 1 y 2.
- Git.
- Conexión a internet.
- Una clave de Gemini con acceso y cuota para el modelo utilizado.

## Instalación en macOS o Linux

Clonar el repositorio:

```bash
git clone --branch gate-3 https://github.com/hrubilars/asistente-agendamiento.git
cd asistente-agendamiento
```

Crear y activar el entorno virtual:

```bash
python3 -m venv venv
source venv/bin/activate
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

Crear la configuración local:

```bash
cp .env.example .env
```

Editar `.env` y completar:

```dotenv
GEMINI_API_KEY=tu_clave_real
```

La clave se guarda únicamente en el archivo local `.env`.
No debe agregarse al repositorio.

## Ejecutar el asistente con catálogo JSON

Modelo predeterminado: `gemini-3.5-flash-lite`.

La elección y sus resultados están documentados en
[Decisión de arquitectura](docs/decision-arquitectura.md).

Desde la raíz del proyecto, con el entorno virtual activo:

```bash
python main.py
```

Ejemplo de consulta:

```text
¿Cuánto cuesta el retrato profesional y cuánto dura?
```

Cuando se recibe una respuesta de la API, el cliente muestra el costo
estimado de la operación y el costo acumulado de la sesión, siempre que
existan tarifas configuradas y datos de uso suficientes.

Si además la respuesta supera la validación, la consola muestra el
tiempo total de consulta y el JSON validado. El tiempo total incluye
las peticiones y las esperas entre reintentos.

El acumulado se mantiene mientras el programa está en ejecución y se
reinicia al iniciarlo nuevamente. En la ejecución actual de `main.py`
se realiza una consulta por sesión.

Si no se puede calcular el costo de una operación, se informa en
pantalla y esa operación no se suma al acumulado. Por ello, el total
solo incluye los costos que se pudieron estimar.

El módulo original del Gate 1 conserva la ejecución directa con
modelo solicitado, latencia y costo estimado:

```bash
python src/consumir_gemini.py
```

La respuesta contiene:

| Clave | Tipo | Significado |
|---|---|---|
| `respuesta` | Texto no vacío | Orientación para el usuario. |
| `requiere_contacto_profesional` | Booleano | Indica si se necesita gestión directa del profesional. |
| `reserva_confirmada` | Booleano | Siempre debe ser `false`. |

La validación automática de estructura no garantiza por sí sola
que todo el contenido del texto sea correcto.

## Catálogo

Los datos de ejemplo están en:

```text
src/datos_profesional.json
```

Incluyen servicios, precios, duración y condiciones del profesional.

## Comparación de modelos

Ejecutar:

```bash
python src/evaluar_modelos.py
```

El script realiza cuatro intentos por modelo y guarda un archivo
nuevo en `docs/evaluaciones/`.

Los registros contienen las condiciones de prueba, respuestas,
latencias, tokens, costos estimados y fallos observados.

Los costos son estimaciones calculadas con las tarifas configuradas.
No representan necesariamente el importe facturado, especialmente
si se utiliza cuota gratuita.

Consultar las tarifas vigentes:
https://ai.google.dev/gemini-api/docs/pricing

## Banco de prompts

Ejecutar desde la raíz del proyecto:

```bash
python -m prompts.test_consistencia
```

El banco contiene tres casos:

1. Consulta de servicios.
2. Solicitud incompleta.
3. Límites de agendamiento.

Se realizan tres intentos por caso contra la API real.

Cada ejecución genera un archivo `registro-*.json` en `prompts/`,
con resultados de validación y errores.

La revisión manual del texto complementa la validación automática.

## Pruebas locales del validador

Ejecutar desde la raíz del proyecto:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Comprueban la aceptación de una respuesta válida y el rechazo de
JSON malformado, estructura incorrecta, claves faltantes, tipos
incorrectos, texto vacío y confirmaciones de reserva.

No realizan llamadas al proveedor ni sustituyen las pruebas de
consistencia con la API real.

## Pruebas automatizadas del cliente — Bloque 14

Ejecutar desde la raíz del proyecto:

```bash
python -m pytest test_cliente.py -v
```

La suite ejecuta 12 casos y cubre:

- Clasificación de errores HTTP y respuesta exitosa.
- Recuperación tras fallos temporales.
- Propagación de errores no reintentables.
- Agotamiento de intentos.
- Cálculo y acumulación del costo estimado.
- Conversión y propagación de errores en `consultar_modelo`.

Utiliza mocks para sustituir las llamadas HTTP y las esperas.
No necesita una API key ni consume tokens.

Para ejecutar también las pruebas del validador JSON:

```bash
python -m pytest test_cliente.py tests/test_validacion_json.py -v
```

## Estado de las pruebas

El 22 de octubre de 2026 se completó la comparación de
`gemini-3.6-flash` y `gemini-3.5-flash-lite`. Se eligió Flash Lite
por costo y cumplimiento de los requisitos evaluados.

El banco ejecutó tres intentos por cada uno de sus tres prompts:
siete respuestas superaron la validación automática y la revisión
manual; dos intentos fallaron por HTTP 503 del proveedor.

Las siete pruebas locales del validador JSON también pasaron.

Evidencias:

- [Comparación y decisión](docs/decision-arquitectura.md)
- [Revisión del banco de prompts](prompts/revision-resultados.md)
- [Ensayo de instalación limpia](docs/verificacion-instalacion.md)
- [Revisión de seguridad](docs/verificacion-seguridad.md)

El 22 de octubre de 2026 se completó correctamente la ejecución
funcional desde el clon de verificación, utilizando Flash Lite
y obteniendo una respuesta JSON validada.

## Errores frecuentes

| Error | Acción |
|---|---|
| Falta `GEMINI_API_KEY` | Revisar el archivo `.env`. |
| HTTP 400 | Revisar los parámetros enviados. |
| HTTP 401 o 403 | Revisar la clave y los permisos. |
| HTTP 404 | Comprobar disponibilidad y acceso al modelo. |
| HTTP 429 | Revisar cuota y límites antes de repetir llamadas. |
| HTTP 503 | Esperar la recuperación del servicio y probar de forma controlada. |
| Tiempo de espera | Revisar conexión y disponibilidad del proveedor. |
| JSON inválido | Revisar la respuesta, las instrucciones y su validación. |

## Documentación

- [Arquitectura del asistente](docs/arquitectura.md)
- [Decisión de modelo y resultados](docs/decision-arquitectura.md)
- [Decisiones de arquitectura](docs/decisiones.md)
- [Limitaciones conocidas](docs/limitaciones.md)
- [Visión del producto](docs/vision-producto.md)

## Decisiones técnicas

El detalle de las decisiones, sus alternativas y sus costos está en
[docs/decisiones.md](docs/decisiones.md).

- **Índice vectorial persistente (D-01).** Permite recuperar fragmentos y
  conservarlos entre reinicios; los cambios del corpus requieren actualizar
  y comprobar el índice.
- **Modo real o simulado explícito (D-02).** El servicio no cambia de modo
  ante una falla del proveedor.
- **Contratos validados en la API (D-03).** Las entradas y errores siguen
  esquemas comunes.
- **Defensa documental en capas (D-04).** Se revisan preguntas, fragmentos,
  citas y cifras; las validaciones tienen límites conocidos.
- **Contexto de seguimiento en memoria por sesión (D-05).** Evita compartir
  referentes entre sesiones; se pierde al reiniciar la API.
- **Frontend y API en servicios separados (D-06).** La clave del modelo queda
  en la API y no se entrega al navegador.
- **Guía de endpoints junto a OpenAPI (D-07).** `docs/api.md` reúne ejemplos,
  mientras FastAPI publica el esquema interactivo.

## Limitaciones conocidas

La [lista completa de limitaciones](docs/limitaciones.md) conserva el origen,
el riesgo, el efecto y la decisión asociada a cada caso:

- **LIM-01:** el contexto de seguimiento se pierde al reiniciar la API.
- **LIM-02:** una falla o falta de cuota del proveedor interrumpe la consulta.
- **LIM-03:** algunas afirmaciones cualitativas pueden requerir revisión.
- **LIM-04:** el filtro de inyección reconoce patrones conocidos, no todas las variantes.
- **LIM-05:** el índice debe actualizarse cuando cambia el corpus.

## Seguridad

- `.env` está excluido mediante `.gitignore`.
- `.env.example` contiene únicamente la referencia de configuración.
- No deben publicarse claves en código, registros ni commits.

## Alcance entregado en Gate 1

La versión entregada en Gate 1 implementó la base comprometida
en la ficha de alineación técnica: una miniaplicación en Python
que interpreta consultas mediante una API de IA, procesa respuestas
y maneja errores.

Se utiliza un profesional de fotografía como caso de ejemplo.

Gate 2 incorpora consulta documental con RAG, fuentes citadas,
evaluación de recuperación, medición, trazabilidad y controles
de seguridad.

La consulta de disponibilidad y la gestión de reservas siguen fuera
del alcance implementado. Su incorporación se definirá en el diseño
funcional del producto final.

FastAPI ya expone las consultas documentales mediante HTTP.
La API y la interfaz React también pueden ejecutarse mediante
Docker Compose, siguiendo la sección de arranque de este README.

## Cliente modular — Bloques 12 y 13

El asistente se ejecuta desde la raíz del proyecto:

```bash
python main.py
```

`main.py` carga el catálogo del profesional, construye las instrucciones
de sistema, consulta el modelo mediante el cliente modular y valida
el JSON antes de mostrarlo.

### Organización

- `main.py`: interacción con el usuario y validación de la respuesta.
- `cliente.py`: consulta del modelo, reintentos y registro de costos.
- `src/consumir_gemini.py`: construcción de peticiones, comunicación
  HTTP y extracción del texto generado.

### Manejo de errores y reintentos

- HTTP 401/403: produce `ValueError`, sin reintentar.
- HTTP 429, HTTP 5xx, errores de conexión y timeout:
  producen `TimeoutError` y permiten reintentos.
- Otros errores HTTP o respuestas inválidas:
  producen `RuntimeError`, sin reintentar automáticamente.

El cliente realiza hasta tres intentos en total. Entre fallos
temporales utiliza backoff exponencial: con la configuración
predeterminada, la espera comienza en dos segundos y aumenta en el
siguiente reintento. Se agrega una variación aleatoria o jitter y se
respeta una espera máxima de 30 segundos.

El cliente se detiene inmediatamente cuando obtiene una respuesta
exitosa y no espera después del último intento.

Si agota los intentos, informa:
“El servicio no respondió tras varios intentos. Intenta más tarde.”

Los reintentos no garantizan resolver una cuota agotada. El encabezado
`Retry-After`, cuando existe, se conserva en el detalle del error;
todavía no modifica automáticamente la espera.

### Verificación realizada

Se verificaron mediante simulaciones, sin llamadas a la API:

- Recuperación después de dos fallos temporales.
- Propagación de credenciales inválidas sin reintentos.
- Detención al agotar los intentos.
- Integración de estos comportamientos en `consultar_modelo`.

También se realizó una consulta real mediante `python main.py`,
con respuesta JSON válida sobre la sesión familiar:
55.000 CLP, 60 minutos y reserva no confirmada.

El 27 de octubre de 2026 se realizó un ensayo de diez consultas reales.
Todas respondieron correctamente y el costo estimado acumulado fue de
USD $0,000265. No se observó un error 429 durante ese ensayo.

También se verificaron mediante simulaciones las esperas exponenciales
y el registro de costos, sin realizar llamadas a la API.

El detalle está en el [registro del ensayo](docs/evaluaciones/ensayo-rate-limit.md).

## Procesamiento de texto — Bloque 15

`pipeline_texto.py` contiene las funciones de limpieza, tokenización
y conteo de palabras.

Pruebas locales, sin llamadas a la API:

```bash
python -m pytest test_pipeline_texto.py -v
```

Evaluación de tres respuestas reales del asistente contra referencias:

```bash
python evaluar_pipeline_texto.py
```

Esta evaluación consume tokens y guarda un registro nuevo en
`docs/evaluaciones/`. Compara el texto antes y después de procesarlo;
la coincidencia de palabras no garantiza que la respuesta sea correcta.

Consultar la [revisión de resultados](docs/evaluaciones/revision-pipeline.md).

## Métricas de texto — Bloque 16

`metricas_texto.py` calcula coincidencias con repeticiones,
precisión, cobertura y F1.

Pruebas locales:

```bash
python -m pytest test_metricas_texto.py -v
```

Calcular métricas sobre las tres respuestas reales guardadas:

```bash
python evaluar_metricas_texto.py
```

Este comando no realiza nuevas llamadas a la API. Guarda las métricas,
sus promedios y los casos ordenados por F1 en un registro nuevo.

Consultar la [revisión de métricas](docs/evaluaciones/revision-metricas.md).

## Revisión cualitativa — Bloque 17

Se generaron veinte respuestas reales con métricas de texto.
Se revisaron diez casos: cinco con menor F1 y cinco con mayor F1,
aplicando corrección factual, completitud y contradicción.

La revisión fue realizada con apoyo de IA y validada por el autor.

- [Resultados](docs/evaluaciones/core17-resultados.json)
- [Revisión manual](docs/evaluaciones/core17-revision-manual.json)
- [Límites de la métrica](docs/limites_metrica.md)

`revision_manual.py` registra las valoraciones acordadas y no
realiza llamadas a la API ni sustituye la lectura de los casos.

## Validación y pruebas HTTP — Bloque 36

Las preguntas se limpian de espacios al principio y al final y deben
tener entre 3 y 500 caracteres. Las entradas inválidas se rechazan
antes de ejecutar el RAG.

Los errores tienen un formato común con `codigo` y `mensaje`.
Los errores 422 incluyen los campos afectados y los errores 500
no exponen detalles internos. Los contratos están documentados
en `/docs`.

### Pruebas internas

```bash
python -m pytest tests/test_api.py -v
```

Resultado verificado: 19 pruebas aprobadas sin llamadas a Gemini.

### Pruebas HTTP reales

Con el servidor en ejecución y el entorno virtual activo:

```bash
python cliente_externo.py
python registrar_pruebas.py
```

La tabla compartida contiene tres casos válidos y diez inválidos.
Las consultas válidas de información utilizan el RAG real.

Resultado: 13 de 13 casos cumplidos.

[Registro de pruebas HTTP](docs/registro_pruebas.md).

### Detección de un fallo deliberado

Se desactivó temporalmente `registrar(app)`. El caso I-09 detectó
el formato incorrecto tanto desde pytest como desde HTTP real:
el estado seguía siendo 405, pero faltaba el campo `codigo`.

Después se restauraron los manejadores, volvieron a pasar las
19 pruebas y se generó el reporte final con todos los casos en PASA.

## Mitigación de alucinaciones — Core 43

El registro de alucinaciones documenta los casos sin respaldo, las
limitaciones de la validación y una consulta de comparación ejecutada con
el RAG real. Para repetir las comprobaciones locales del Core 43, activa el
entorno virtual e instala las dependencias de desarrollo si aún no están
instaladas. Luego ejecuta:

```bash
python verificar_mitigaciones.py
```

El verificador agrupa 21 casos sobre inyección de prompt,
filtrado de documentos, respuestas sin respaldo, errores del modelo e
índice desactualizado. Incluye las sondas H-04 y H-05, que comprueban
limitaciones conocidas. Para A-07 se simula la aceptación de la entrada y se comprueba
que la API descarte una cifra sin respaldo. Una prueba independiente llama al filtro real con una consulta legítima
y un encabezado inocuo que coincide con una regla. LIM-04 describe qué
acredita cada prueba. No llama a Gemini ni a servicios remotos. El detalle
de los casos y sus límites está en el
[registro de alucinaciones](docs/registro_alucinaciones.md) y la
[matriz de riesgos](docs/matriz-riesgos.md).

## Decisiones y limitaciones — Core 45

La [ficha de decisiones](docs/decisiones.md), el
[registro de limitaciones](docs/limitaciones.md) y la
[matriz de riesgos](docs/matriz-riesgos.md) reúnen la evidencia de esta
actividad. Para comprobar los vínculos y las pruebas de cada riesgo,
ejecuta desde la raíz con las dependencias de desarrollo instaladas:

```bash
python verificar_decisiones.py
python verificar_riesgos.py
```

## Docker — verificación inicial

Se construyó la imagen `asistente-agendamiento:0.1` y se verificó
el arranque de la API con usuario sin privilegios y comprobación
de salud.

En la primera corrida pasaron once casos HTTP, con salud y entradas
inválidas. La corrida posterior con la imagen `asistente-agendamiento:0.2`,
la configuración externa y el índice montado pasó los 13 casos HTTP,
incluidas las dos consultas documentales con el RAG real.

[Evidencia de la verificación inicial](docs/evaluaciones/docker-arranque.md).
[Evidencia de las consultas con el RAG real](docs/evaluaciones/docker-rag.md).

Para preparar el entorno local de desarrollo y pruebas:

```bash
python -m pip install -r requirements-dev.txt
```

## Evidencia de los requisitos del proyecto

| Requisito | Dónde revisar |
|---|---|
| R1 · Aplicación funcional | Guías de instalación de este README y [registro de ejecución](docs/registro_ejecucion.md). |
| R2 · LangChain | [Modelo de chat y ruta RAG](servicio/logica.py), [plantilla de chat](responder_corpus.py) y [recuperación](recuperar_corpus.py). Estos módulos contienen la evidencia de implementación. |
| R3 · Cadena y RAG | [Flujo y decisiones](docs/arquitectura.md#flujo-de-una-consulta-documental). |
| R4 · Prompts | [Plantilla de chat](responder_corpus.py) y [pruebas de roles](tests/parciales/test_prompt.py). |
| R5 · Defensa | [Filtro](seguridad_rag.py), [plantilla delimitada](responder_corpus.py) y [pruebas de entrada](test_seguridad_preguntas.py). |
| R6 · Corpus e índice | [Corpus](docs/corpus/), [indexador](indexar_corpus.py) y [búsqueda](recuperar_corpus.py). |
| R7 · API | [Punto de entrada FastAPI](servicio/main.py) y [referencia HTTP](docs/api.md). |
| R8 · Pruebas | [Pruebas locales](tests/) y `python -m pytest -v`. |
| R9 · Documentación | [Arquitectura, flujo y decisiones](docs/arquitectura.md). |
| R10 · Secretos | [Plantilla de configuración](.env.example) y [reglas de exclusión](.gitignore). |
| R11 · Docker | [Dockerfile](Dockerfile), [Compose](compose.yml) y [ensayo registrado](docs/registro_ejecucion.md). |
| R12 · Observabilidad | Resumen operativo en `logs/rag.jsonl` y registro de demostración descrito a continuación. |

### Comprobar la actualización del índice

Con el índice real inicializado y el perfil previsto, ejecuta dos veces
`docker compose run --rm --no-deps api python indexar_corpus.py actualizar`.
En la segunda ejecución sin cambios deben aparecer cero embeddings nuevos y
cero fragmentos retirados. Comprueba los fragmentos y sus citas con
`docker compose run --rm --no-deps api python recuperar_corpus.py "¿Cuánto cuesta la sesión familiar?" --k 2`
para el perfil de fotografía.

### Elegir un profesional desde el inicio

Con el perfil principal de fotografía, abre `http://localhost:8088` y
elige Fotografía o Profesor particular. Nginx conserva `/api` para la
instancia principal y dirige `/api-profesor` a la segunda instancia.
Cada perfil conserva sus documentos, su índice y su archivo de agenda.
El chat mantiene una conversación por perfil mientras la página esté abierta.

En modo simulado ambos perfiles funcionan sin un índice preparado. En
modo real, si todavía no has creado el índice del profesor, ejecútalo una vez:

```bash
docker compose run --rm --no-deps api-profesor python indexar_corpus.py indexar
```

Si ya existe, usa el subcomando `verificar` o `actualizar` según corresponda.
Si arrancas con `PERFIL_PROFESIONAL=profesor`, la ruta principal conserva
ese perfil y la portada muestra solo el chat del profesor.

### Registro de demostración

Cada consulta RAG completada reúne tiempos, tokens y costo en el evento
`consulta_finalizada` de `logs/rag.jsonl`. Ese registro usa una huella
para identificar la pregunta. Para obtener una línea con la pregunta
ficticia completa, prepara el modo simulado y levántalo así:

```bash
REGISTRO_DEMO=1 PERFIL_PROFESIONAL=fotografia docker compose -f compose.yml -f compose.pruebas.yml up -d --build --wait
```

Desde la interfaz, envía exactamente «¿Cuánto cuesta la sesión familiar?».
Luego lee la última línea del archivo de evidencia:

```bash
docker compose exec api tail -n 1 /app/logs/consultas_demo.jsonl
```

Solo las preguntas fijas del guion generan ese archivo en modo simulado.
Los campos de tokens y costo aparecen como `null` cuando el modelo
simulado no informa consumo. El registro real guarda el consumo reportado
por el proveedor y el costo estimado cuando puede calcularlo.
