# Limitaciones conocidas

Cada fila señala dónde se observó la limitación, el riesgo que la cubre,
su efecto y la decisión tomada. Los identificadores se conservan aunque
una limitación cambie o se resuelva.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|---|---|---|---|---|---|
| LIM-01 | No conserva el referente del servicio después de reiniciar el proceso de la API. | `servicio/logica.py::_servicios_por_sesion`; `tests/test_modo_rag.py::test_seguimiento_pierde_contexto_tras_reinicio` | R7 | Una pregunta como «¿y cuánto dura?» ya no identifica el servicio anterior y la API pide aclararlo. | Se mantiene el estado en memoria para esta versión; si falta el contexto, se pregunta de nuevo en vez de adivinar (D-05). |
| LIM-02 | No puede completar consultas cuando Gemini no está disponible o se agota la cuota. | `docs/matriz-riesgos.md#R6`; `tests/test_core43.py::test_fallo_del_modelo_no_expone_datos_ni_finge_una_respuesta` | R6 | La persona recibe un error controlado y debe volver a intentar cuando el proveedor esté disponible. | Se informa el fallo sin inventar una respuesta ni activar el modo simulado silenciosamente (D-02). |
| LIM-03 | No valida todas las afirmaciones cualitativas ni la atribución correcta de datos cuando una respuesta compara varios servicios. | `docs/registro_alucinaciones.md#alcance-y-decision`; `docs/matriz-riesgos.md#R3` | R3 | Una respuesta puede contener una afirmación cualitativa sin respaldo suficiente aunque cite documentos existentes. | Se conserva la validación de cifras y citas, y se revisan manualmente las comparaciones relevantes (D-04). |
| LIM-04 | El filtro por patrones no reconoce todas las formas posibles de inyección de instrucciones. | `seguridad_rag.py::validar_pregunta_segura`; `docs/matriz-riesgos.md#R1` | R1 | Una variante que no coincide con los patrones conocidos podría llegar a las etapas posteriores del RAG. | Se mantienen los filtros de entrada, fragmentos y salida, y se amplían cuando una prueba reproducible muestre una variante no cubierta (D-04). |
| LIM-05 | El índice de Chroma no se actualiza automáticamente cuando cambia un documento del corpus. | `indexar_corpus.py::verificar`; `tests/test_core43.py::test_verificar_indice_detecta_documento_desactualizado` | R5 | Una instancia que use un índice antiguo podría responder con una política anterior hasta que se actualice el índice. | Después de cambiar el corpus se ejecuta la actualización incremental y se verifica que el índice coincida (D-01). |
