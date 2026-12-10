# Visión del producto

## Propósito

Construir un asistente inteligente de atención y agendamiento para
profesionales independientes, que facilite responder consultas y
gestionar solicitudes de hora con información confiable y supervisión
del profesional.

El caso inicial utiliza un catálogo de servicios de fotografía.
La solución se inspira en plataformas como Encuadrado, pero no busca
replicar todas sus funcionalidades durante el curso.

## Experiencia objetivo

1. El cliente consulta servicios, precios, duración y condiciones.
2. El asistente responde utilizando información del profesional.
3. Cuando corresponda, consulta documentos y cita sus fuentes.
4. Ante una solicitud de hora, identifica la información necesaria.
5. Utiliza herramientas para consultar disponibilidad y gestionar
   solicitudes, según las integraciones y reglas que se implementen.
6. El profesional conserva la supervisión de las reservas y sus reglas
   de confirmación.

Esta experiencia representa la visión objetivo. No implica que todas
estas capacidades ya estén implementadas.

## Estado actual

El producto ya reúne la consulta documental y la gestión de solicitudes
en una aplicación web. El repositorio incluye:

- Interfaz React servida por Nginx y una API FastAPI en Docker Compose.
- RAG con Chroma persistente, respuestas con citas y abstención cuando
  los documentos no aportan información suficiente.
- Dos perfiles de demostración, fotografía y profesor, seleccionados
  por configuración; cada uno utiliza su propio catálogo y corpus.
- Agenda SQLite con disponibilidad, solicitudes pendientes y decisiones
  del profesional. La aprobación requiere una clave de demostración.
- Seguimiento de la referencia al servicio durante la sesión de chat.
- Revisión de preguntas y documentos, control de citas, versionado de
  prompts y aprobación humana de cambios mediante LangGraph.
- Registros estructurados con `trace_id`, consumo y costo estimado
  de generación, sin guardar el texto completo de las consultas.
- Pruebas automatizadas, escenarios HTTP, mediciones y registros de
  ejecución documentados en `docs/`.

El agente de terminal con herramientas del catálogo se conserva como
un ejercicio separado. La API web usa el flujo documental y las
herramientas de agenda de la aplicación.

Los servicios, horarios, contactos y perfiles son datos ficticios.
La aplicación no se conecta a calendarios externos ni procesa pagos.
El cliente solicita una hora; el profesional conserva la decisión
de confirmarla o rechazarla.

## Evolución prevista

### Gate 1 — Base técnica entregada

Miniaplicación Python con consumo de API, instrucciones de sistema,
catálogo, procesamiento de respuestas y manejo de errores.

### Gate 2 — RAG documental

RAG persistente, recuperación evaluada, respuestas con fuentes,
seguridad, decisión de personalización, observabilidad y mediciones.
El repositorio conserva estas piezas y las integra con la API.

### Gate 3 — Integración del producto

La integración incluye API, persistencia, interfaz web, agenda y ejecución
con Docker Compose. La revisión cruzada de instalación no es requerida,
según la confirmación de la profesora. El autor hará un ensayo de instalación
limpia. El único video de demostración se preparará para la rama `gate-3`,
que se organizará como la versión de entrega tipo producción.

## Límites del alcance actual

- No incluye sincronización con calendarios externos, pagos ni cuentas
  de usuario o panel comercial completo.
- No incluye solicitudes de cambio o cancelación de reservas.
- Opera con un perfil por instancia y datos de demostración; no procesa
  información real de clientes.

## Criterios de éxito del producto

- Entregar información coherente con el catálogo y los documentos.
- Distinguir orientación, solicitud y reserva confirmada.
- No afirmar que realizó acciones que no puede ejecutar.
- Respetar las reglas y autorizaciones del profesional.
- Manejar fallos con mensajes comprensibles y reintentos acotados.
- Permitir verificar el funcionamiento mediante pruebas.
- Documentar instalación, límites y consumo estimado.

Estos criterios orientan el producto y no sustituyen las rúbricas
oficiales del curso.

## Regla para priorizar avances

Cada cambio debe cumplir un requisito del curso o aportar a la
experiencia objetivo.

Los ejercicios aislados sirven para verificar componentes y no se
convierten automáticamente en funcionalidades del producto.

Ante una diferencia entre esta visión, la ficha de alineación y una
rúbrica, revisar y documentar la decisión antes de ampliar el alcance.
