# Arquitectura del asistente para profesionales independientes

Documentación actualizada: 30 de noviembre de 2026.

## Objetivo

Orientar consultas sobre servicios y políticas de un profesional
independiente, utilizando información verificable y fuentes citadas.

La fotografía es el caso de demostración. No limita el producto
a profesionales de esa especialidad.

## Arquitectura actual — Gate 2

La entrada instrumentada es `registro_rag.py`. Recupera documentos,
filtra el contexto, genera una respuesta y registra tiempos y consumo.

```mermaid
flowchart TD
    A["Pregunta del usuario"] --> B{"Validación de entrada"}
    B -->|Rechazada| C["Error controlado"]
    B -->|Aceptada| D["Embedding y búsqueda en Chroma"]
    D --> E["Filtro de documentos y contexto numerado"]
    E --> F{"¿Queda evidencia utilizable?"}
    F -->|No| G["Abstención sin generación"]
    F -->|Sí| H["Gemini con prompt activo"]
    H --> I["Registro de consumo"]
    I --> J["Validación de respuesta y citas"]
    J -->|Válida| K["Respuesta con fuentes"]
    J -->|Inválida| C
```

Los eventos de la ruta instrumentada comparten un `trace_id`.
Si falla la validación de la respuesta, se conserva el consumo
reportado por el modelo y se registra el fallo.

La ausencia de fragmentos utilizables permite abstenerse sin generar.
Si existen fragmentos pero no responden la pregunta, las instrucciones
piden al modelo declarar que no dispone de información suficiente.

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

## Documentos e índice

El corpus de demostración contiene cinco documentos en `docs/corpus/`:
dos servicios y tres documentos sobre agendamiento, cancelaciones y pagos.

El índice Chroma se guarda localmente en `vectorstore/`, excluido de Git.
En una instalación nueva debe construirse siguiendo el README.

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
- La aplicación no consulta disponibilidad ni registra, envía,
  modifica, cancela o confirma reservas.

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

## Agente documental con memoria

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

La aplicación todavía no consulta disponibilidad ni registra,
envía o confirma reservas.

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

Las 35 pruebas seleccionadas de seguridad, integración, supervisión,
prompt activo y consumo pasaron el 25 de noviembre de 2026.
Estas pruebas utilizan simulaciones y no sustituyen el ensayo real.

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