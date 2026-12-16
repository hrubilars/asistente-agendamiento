# Arquitectura del asistente para profesionales independientes

Documentación actualizada: 11 de diciembre de 2026.

## Objetivo

Orientar consultas sobre servicios y políticas de un profesional
independiente, utilizando información verificable y fuentes citadas.

La fotografía es el caso de demostración. No limita el producto
a profesionales de esa especialidad.

## Arquitectura de la aplicación

El navegador accede al selector de profesionales en React, servido por
Nginx. Nginx dirige `/api` a la API principal y `/api-profesor` a la
instancia del profesor. Ambas usan la misma imagen de FastAPI y derivan
las consultas documentales al RAG y las operaciones de agenda a SQLite.
La portada ofrece ambos chats cuando el perfil principal es fotografía.
Cada chat conserva su conversación mientras la página esté abierta.

```mermaid
flowchart TD
    A["Navegador"] --> B["React y Nginx"]
    B -->|/api| C["FastAPI · Perfil principal"]
    B -->|/api-profesor| P["FastAPI · Profesor"]
    C --> D{"Tipo de operación"}
    P --> D
    D -->|Consulta| E["RAG: seguridad, Chroma, Gemini y citas"]
    D -->|Agenda| F["SQLite: horarios, solicitudes y decisiones"]
    E --> G["Respuesta y fuentes"]
    F --> H["Resultado de la operación"]
    C --> I["Logs de la API principal"]
    P --> J["Logs de la API del profesor"]
```

La API expone `GET /salud`, `POST /consultas`, `GET /disponibilidad`,
`POST /solicitudes`, `GET /solicitudes/{identificador}` y
`POST /solicitudes/{identificador}/decision`. La referencia y los
formatos de solicitud y respuesta están en [docs/api.md](api.md).

La ruta instrumentada del RAG registra recuperación, generación, consumo,
validación de citas y cierre con un `trace_id`. Si no hay contexto utilizable
o la respuesta no cumple los controles, el asistente se abstiene.

## Componentes principales

| Archivo | Responsabilidad |
|---|---|
| `indexar_corpus.py` | Crear, verificar y actualizar el índice persistente. |
| `recuperar_corpus.py` | Buscar fragmentos y construir el contexto con su mapa de citas. |
| `seguridad_rag.py` | Revisar preguntas y filtrar documentos mediante patrones sospechosos. |
| `responder_corpus.py` | Generar respuestas documentales y validar sus citas. |
| `registro_rag.py` | Instrumentar el RAG con tiempos, consumo y eventos correlacionados. |
| `logging_rag.py` | Proporcionar logs JSON y contexto de trazabilidad. |
| `registro_prompts.py` | Registrar versiones de prompts y sus huellas. |
| `grafo_supervision.py` | Pausar el flujo para aprobar o rechazar una propuesta de prompt. |
| `prompt_activo.py` | Aplicar la decisión y cargar la versión seleccionada. |
| `agente_con_herramientas.py` | Ofrecer herramientas del catálogo y memoria de conversación. |
| `agente_documental.py` | Coordinar la conversación documental con memoria por sesión. |
| `herramienta_documental.py` | Exponer el RAG como herramienta y conservar respuesta, fuentes y trazabilidad. |
| `servicio/main.py` | Exponer la consulta documental y la agenda mediante FastAPI. |
| `servicio/logica.py` | Seleccionar el modo RAG, conservar contexto de servicio y dirigir consultas de disponibilidad y solicitudes a la agenda. |
| `servicio/agenda.py` | Consultar cupos, registrar solicitudes y guardar decisiones en SQLite. |
| `frontend/src/` | Interfaz React para consultas y solicitudes de hora. |
| `compose.yml` | Ejecutar la API y la interfaz, conectar los servicios y conservar volúmenes. |

## Documentos e índice

Hay corpus de demostración para fotografía y para profesor particular.
Cada perfil usa cinco documentos bajo `docs/corpus/`. Compose comparte
el volumen `indice` entre ambas instancias. Fotografía usa
`/app/vectorstore` y el profesor `/app/vectorstore/profesor`. En modo
real, construye el índice de cada perfil que vayas a usar siguiendo el
README. La agenda usa archivos SQLite separados por perfil dentro del
volumen `configuracion`. Cada instancia tiene su propio volumen de
registros, con eventos correlacionados por `trace_id`.

La verificación permite reabrir el índice sin recalcular los embeddings
del corpus. La actualización conserva los fragmentos sin cambios y
procesa los nuevos o modificados.

## Seguridad y límites

- La pregunta se revisa antes de recuperar documentos.
- Los documentos sospechosos se excluyen antes de construir el contexto.
- Las reglas del sistema se mantienen separadas de la pregunta.
- Las citas deben corresponder al contexto aceptado.
- La existencia de una cita no demuestra por sí sola que respalde
  semánticamente toda la afirmación.
- Los patrones de detección son una defensa básica: no garantizan
  bloquear todos los ataques.
- Las solicitudes usan horarios simulados y requieren aprobación explícita
  del profesional para confirmar una reserva.
- No hay sincronización con calendarios externos, pagos ni cuentas de usuario.

Los logs operativos evitan copiar preguntas, documentos o mensajes
completos de error. Los registros de evaluación pueden contener
preguntas y respuestas del caso simulado y deben revisarse antes
de publicarlos.

## Versionado y supervisión

LangGraph permite revisar una propuesta de prompt mediante una pausa
y una decisión humana. La versión aprobada se utiliza en las consultas
posteriores del RAG.

El punto de control del grafo utiliza memoria del proceso.
La selección activa se conserva localmente mediante `prompt_activo.py`.
No se ha implementado un sistema de usuarios, roles o aprobaciones remotas.

## Agente documental de terminal

El asistente dispone de un agente documental que integra el RAG
mediante la herramienta consultar_documentos.

El agente interpreta la consulta y utiliza el historial para resolver
preguntas de seguimiento. La herramienta recupera información del
índice persistente y devuelve la respuesta documental, sus fuentes
y el trace_id de la consulta.

La respuesta de la herramienta se entrega directamente al usuario,
sin una reescritura posterior del agente que pueda alterar las citas.

### Componentes

- agente_documental.py: construye el agente y permite mantener una
  conversación desde la terminal.
- herramienta_documental.py: expone el RAG instrumentado como una
  herramienta con argumentos validados.
- registro_rag.py: ejecuta la recuperación, los controles de seguridad,
  la generación, la validación de citas y el registro de consumo.

### Memoria y límites

Cada sesión conserva un historial independiente durante la ejecución.
El historial se pierde al cerrar el programa.

Los tiempos, tokens y costos registrados corresponden al RAG;
no incluyen las llamadas adicionales del planificador del agente.
El costo de embeddings tampoco está incluido en la estimación.

Este agente de terminal se conserva como una entrada de ejecución aparte.
La consulta de agenda del producto web se implementa en la API y no depende
de este agente.

### Verificación

El 26 de noviembre de 2026 se verificaron nueve pruebas automatizadas
del agente y de la herramienta documental, sin llamadas a Gemini.

También se comprobó una conversación real: consulta de precio,
seguimiento sobre duración y abstención ante una dirección ausente
del corpus.

Consultar la [evidencia del agente documental](evaluaciones/agente-documental.md).

## Observabilidad y evaluación

Se registran tiempos por etapa, tokens informados por el proveedor
y costo estimado de generación.

El costo del embedding se declara desconocido cuando no se dispone
de información suficiente; no se considera gratuito automáticamente.

El banco de recuperación contiene diez consultas:
nueve con fuentes esperadas y una sobre información ausente.

Las evidencias se actualizan por actividad en `docs/registro_ejecucion.md`,
`docs/registro_alucinaciones.md` y `docs/matriz-riesgos.md`. Las pruebas
simuladas no sustituyen las consultas manuales con el RAG real ni el
ensayo de instalación limpia siguiendo el README. El único video de
demostración se preparará para la rama `gate-3`, destinada a la entrega
limpia del producto.

El ensayo desde un clon limpio verificó instalación, indexación,
persistencia, actualización, aprobación del prompt y una consulta
real con respuesta citada y trazabilidad.

- [Ensayo limpio de Gate 2](verificacion-instalacion-gate2.md)
- [Matriz de riesgos](matriz-riesgos.md)
- [Decisión de personalización](../decision_personalizacion.md)

## Antecedente — Gate 1

La primera versión utilizaba el catálogo JSON, llamadas HTTP a Gemini
y validación de una respuesta JSON con tres campos.

Ese contrato corresponde a la versión inicial. La salida documental
del RAG contiene texto y fuentes; no se confunde con aquel contrato.

![Arquitectura de Gate 1](diagrama_arquitectura.png)

[Diagrama editable de Gate 1](diagrama_arquitectura.drawio)

[Decisión inicial de modelo](decision-arquitectura.md)

## Flujo de una consulta documental

```mermaid
flowchart TD
    A["FastAPI valida la solicitud"] --> B["Filtro de entrada"]
    B --> C["Recuperación en Chroma: k=2"]
    C --> D{"Hay fragmentos aceptados"}
    D -->|Sí| E["Prompt system y human con contexto delimitado"]
    E --> F["Modelo de chat y extracción de texto"]
    F --> G["Validación de citas y cifras"]
    D -->|No| H["Abstención"]
    G -->|Respuesta respaldada| I["Respuesta con fuentes"]
    G -->|Respuesta descartada| H
    I --> J["Resumen JSONL de la consulta"]
    H --> J
```

Los comandos de agenda se resuelven con SQLite. El flujo del diagrama
corresponde a las preguntas documentales.

### Decisiones del recorrido

- **Cadena y RAG.** La ruta de la API arma el prompt, invoca el modelo y
  extrae y valida el texto en pasos explícitos. Esto permite medir cada
  etapa y leer el consumo antes de convertir el mensaje en texto.
  El RAG aporta evidencia del corpus y permite citarla.
- **Modelo.** Usamos Gemini Flash Lite por costo y cumplimiento en los
  casos evaluados. La comparación y sus límites están en
  [decisión de arquitectura](decision-arquitectura.md).
- **Fragmentos.** El indexador usa `chunk_size=300` y
  `chunk_overlap=30` caracteres. Los documentos son breves y un
  fragmento debe mantener cerca cada regla y su condición. El solapamiento
  conserva parte del contexto cuando hay un corte.
- **Recuperación.** La API usa `k=2`. Reducirlo a uno perdió la segunda
  fuente en casos comparativos de la ejecución simulada.
  [Bitácora de ajustes](bitacora_ajustes.md).
- **Herramientas.** Chroma recupera las fuentes. Las herramientas de agenda
  consultan SQLite con el servicio y la fecha del perfil activo. La
  disponibilidad admite preguntas en lenguaje natural y el formato
  explícito. Para crear una solicitud se acepta una petición directa en
  un solo mensaje con servicio, fecha, hora y correo, o el comando
  explícito. La decisión del profesional requiere autorización en la API.
