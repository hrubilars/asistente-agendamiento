# Plan de pruebas parciales

Las pruebas comprueban cuatro componentes del asistente documental
sin llamadas a Gemini ni uso de Docker.

Los dobles sustituyen las dependencias externas, no la función probada.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| recuperar_fragmentos | Almacén, pregunta y k | Lista de documentos | Almacén simulado | tests/parciales/test_recuperacion.py | Ignorar el k solicitado y utilizar siempre 2 | sí |
| formatear_contexto | Documentos con fuente | Texto numerado y mapa de citas | Documentos locales | tests/parciales/test_contexto.py | Iniciar la numeración en cero | sí |
| construir_prompt | Pregunta y contexto | Mensajes de sistema y usuario | Selección del prompt controlada | tests/parciales/test_prompt.py | Omitir el contexto del mensaje | sí |
| validar_citas | Respuesta y mapa de citas | Fuentes citadas o error | Ninguno | tests/parciales/test_citas.py | Devolver un mapa vacío ante una cita inexistente | sí |

## Resultados observados

- Recuperación: una prueba detectó que se ignoraba el k solicitado.
- Contexto: dos pruebas detectaron la numeración desde cero.
- Prompt: una prueba detectó la ausencia del contexto.
- Citas: dos casos detectaron que no se rechazaban referencias inexistentes.

Los cuatro defectos se aplicaron mediante verificar_defectos.py
sobre copias temporales.

Después del ensayo, las 19 pruebas originales pasaron.
git diff no mostró modificaciones en recuperar_corpus.py
ni responder_corpus.py.

## Límites

Estas pruebas no miden la calidad semántica de Chroma ni las
respuestas reales de Gemini. Tampoco comprueban el navegador
ni la comunicación entre contenedores.

La prueba de recuperación comprueba la delegación al almacén
y la conservación de su salida; no evalúa su algoritmo de búsqueda.