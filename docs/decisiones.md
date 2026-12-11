# Decisiones de arquitectura

El README resume estas decisiones. Aquí queda el contexto, las alternativas
consideradas y el costo aceptado en cada caso.

## D-01 Índice vectorial persistente para el RAG

- **Estado:** vigente
- **Contexto:** El asistente consulta catálogos que pueden crecer y debe
  recuperar fragmentos con contenido relacionado, conservando el índice entre
  reinicios.
- **Decisión:** Se generan embeddings y se almacenan los fragmentos en Chroma.
  El indexador permite verificar y actualizar el índice frente al corpus.
- **Alternativas descartadas:** Buscar solo por coincidencia literal limitaría
  las consultas a las mismas palabras del documento. Mantener todo el índice
  únicamente en memoria obligaría a reconstruirlo al reiniciar.
- **Costo:** La indexación requiere acceso al proveedor y el índice no se
  actualiza al editar un Markdown; hay que ejecutar el indexador y comprobarlo
  antes de usar el cambio (LIM-05).

## D-02 Modo real explícito y modo simulado para pruebas

- **Estado:** vigente
- **Contexto:** Las pruebas y demostraciones deben poder ejecutarse sin llamar
  a Gemini, y un fallo del proveedor no debe convertirse silenciosamente en
  una respuesta simulada.
- **Decisión:** `RAG_MODO` selecciona `real` o `simulado`. El servicio informa
  el modo activo y no cambia de uno a otro ante un error.
- **Alternativas descartadas:** Cambiar automáticamente a simulación ocultaría
  la indisponibilidad del proveedor. Exigir Gemini en cada prueba impediría
  comprobar las rutas sin conexión ni consumo de cuota.
- **Costo:** Si el proveedor está indisponible, la consulta no se completa y
  la persona debe intentarlo más tarde (LIM-02).

## D-03 Validación en los bordes de la API

- **Estado:** vigente
- **Contexto:** La API recibe entradas externas y sus clientes necesitan
  respuestas de error consistentes para decidir cómo continuar.
- **Decisión:** Los esquemas validan los campos antes de ejecutar la lógica;
  los errores controlados usan una estructura común y no repiten datos
  privados enviados por el cliente.
- **Alternativas descartadas:** Validar solo dentro de cada herramienta
  permitiría contratos distintos entre rutas. Devolver excepciones crudas
  expondría detalles internos y obligaría a cada cliente a interpretar
  mensajes distintos.
- **Costo:** Se mantienen modelos y manejadores específicos para las rutas,
  que deben actualizarse cuando cambie el contrato.

## D-04 Defensas en capas para las consultas documentales

- **Estado:** vigente
- **Contexto:** Un prompt por sí solo no impide instrucciones maliciosas ni
  garantiza que una afirmación generada tenga respaldo documental.
- **Decisión:** Se revisan preguntas y fragmentos recuperados, se validan las
  citas y las cifras reconocidas, y la API contiene respuestas sin respaldo.
- **Alternativas descartadas:** Confiar solo en las instrucciones del modelo
  deja todo el control en la generación. Bloquear cualquier consulta que
  contenga palabras sensibles rechazaría preguntas legítimas.
- **Costo:** Los filtros por patrones y la revisión numérica son parciales;
  afirmaciones cualitativas incorrectas aún pueden requerir revisión manual
  (LIM-03 y LIM-04).

## D-05 Contexto de seguimiento acotado al proceso

- **Estado:** vigente
- **Contexto:** Una conversación debe recordar el servicio al que se refiere
  una pregunta breve, sin compartir ese referente con otras sesiones.
- **Decisión:** La API conserva el nombre del servicio en una estructura
  ordenada en memoria, separada por `session_id`, con un límite de sesiones.
- **Alternativas descartadas:** Un referente global mezclaría conversaciones.
  Persistir todo el historial requeriría almacenamiento, retención y controles
  adicionales que no están en el alcance actual.
- **Costo:** El referente se pierde al reiniciar el proceso; en ese caso la
  API pide identificar nuevamente el servicio (LIM-01).

## D-06 Frontend y API en Docker Compose

- **Estado:** vigente
- **Contexto:** La interfaz necesita servir los archivos de React y enviar las
  peticiones a FastAPI sin recibir la clave del modelo.
- **Decisión:** Nginx sirve el frontend y reenvía `/api/` y `/api-profesor/`
  por la red interna de Docker Compose. Las dos instancias reutilizan la
  misma imagen de FastAPI, con un perfil por proceso y su propio registro.
- **Alternativas descartadas:** Incluir la clave en el frontend la expondría
  al navegador. Servir una sola página desde FastAPI no comprobaría la
  comunicación entre los contenedores. Resolver ambos perfiles dentro
  de una misma API exigiría seleccionar el corpus, la agenda y el
  contexto de sesión en cada petición.
- **Costo:** Se construyen dos imágenes y se ejecutan tres contenedores.
  El frontend espera la salud de ambas APIs. En modo real, cada perfil
  necesita su índice preparado para responder consultas documentales.

## D-07 Referencia de API en Markdown además de OpenAPI

- **Estado:** vigente
- **Contexto:** El esquema OpenAPI describe contratos, pero no reúne por sí
  solo ejemplos de uso, errores observados y decisiones del servicio.
- **Decisión:** Se mantiene `docs/api.md` con ejemplos y se conserva la
  documentación interactiva que genera FastAPI.
- **Alternativas descartadas:** Usar solo `/docs` dificultaría revisar la guía
  fuera de una instancia activa. Mantener ejemplos sin contrastarlos con los
  esquemas puede desactualizar el documento.
- **Costo:** Hay que revisar los ejemplos cuando cambian los endpoints o sus
  respuestas.
