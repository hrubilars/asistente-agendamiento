# Registro de alucinaciones · Bloque 43

Fecha de la comprobación: 7 de diciembre de 2026.

Usé un modelo doble que devuelve una respuesta preparada y dos
fragmentos del catálogo. Así pude repetir los mismos casos desde
la cadena documental y el flujo instrumentado de FastAPI sin usar
Gemini, embeddings ni Chroma remoto.

## Resultado antes y después

| Caso | Antes | Después |
|---|---|---|
| Sesión familiar a $99.000 CLP con una cita existente. | La respuesta inventada llegaba al usuario. | Abstención sin fuentes. |
| Sesión familiar a $35.000 CLP, citando la ficha familiar aunque ese importe corresponde al retrato. | La cifra incorrecta llegaba al usuario. | Abstención sin fuentes. |
| Sesión familiar de 45 minutos, citando la ficha familiar. | La duración incorrecta llegaba al usuario. | Abstención sin fuentes. |
| Duración correcta con cita seguida de un precio inventado en otra oración sin cita. | El precio inventado llegaba al usuario. | Abstención sin fuentes. |
| Comparación con los dos importes y duraciones correctos, separados por servicio y con sus fuentes. | La respuesta conservaba las dos fuentes. | La respuesta conserva las dos fuentes. |

Antes del ajuste fallaron ocho de las diez comprobaciones. Después
pasaron las diez. Además comprobé desde `POST /consultas` que el
precio inventado se transforma en la respuesta de abstención con
HTTP 200 y lista vacía. El log conserva el evento de descarte y
el registro de consumo, sin guardar el texto generado.

## Alcance y decisión

- El control reconoce importes enteros expresados en CLP con signo
  de pesos, `CLP` o `pesos`, y duraciones enteras en minutos, horas o días.
- Cada tramo se compara con sus propias citas. Si una cifra
  reconocida carece de respaldo, el asistente devuelve la abstención.
- Una afirmación cualitativa como «se admite pago en línea», o una
  asignación incorrecta entre dos servicios con ambas fuentes en el
  mismo tramo, puede pasar el control. Mantengo revisión manual para
  esos casos y registro el riesgo R3 como parcial.
- El HTTP 500 reapareció al comparar servicios con Gemini. La traza
  anterior acotaba el incidente al procesamiento posterior a la
  generación. El mensaje exacto del fallo sigue sin confirmar.
- Probé tres entradas adicionales a la API con el modelo doble:
  texto vacío, texto sin citas y una cita fuera del contexto. Ahora
  se registran como descartes con motivos distintos y la API devuelve
  la abstención. Un fallo del proveedor sigue el manejo de errores
  de la API.

## Comprobación en Compose con Gemini

Después de reconstruir la imagen de la API, el contenedor quedó en
estado `Healthy`. Repetí desde el navegador la consulta «¿En qué se
diferencian la sesión familiar y el retrato profesional en precio y
duración?». La respuesta dio el retrato a $35.000 CLP y 45 minutos,
y la sesión familiar a $55.000 CLP y 60 minutos, con una cita a la
ficha de cada servicio.

Esta corrida comprueba que la comparación correcta sigue funcionando
en modo real. Los descartes por respuestas defectuosas se verificaron
por separado con el modelo doble.

## Repetir la comprobación

El verificador de mitigaciones ejecuta 17 casos de las pruebas existentes:
rechazo de preguntas sospechosas, filtrado de documentos, contención de
respuestas sin respaldo, manejo de errores e índice actualizado.

```bash
python verificar_mitigaciones.py
python -m pytest -q test_integracion_seguridad_rag.py tests/test_core43.py
python verificar_riesgos.py
```

## Sondas de limitaciones del Core 43

Estas sondas usan texto simulado y una fuente controlada. No llaman a Gemini.

| Sonda | Qué pone a prueba | Resultado esperado con el control actual | Decisión |
|---|---|---|---|
| H-04 | Un precio correcto acompañado de una condición de pago ausente del fragmento. | La cifra tiene respaldo y la condición adicional pasa sin comprobarse. | Mantener revisión manual de afirmaciones cualitativas. |
| H-05 | Una duración incorrecta escrita con palabras. | La expresión queda fuera de la extracción numérica y pasa sin comprobarse. | Mantener revisión manual de duraciones escritas con palabras. |

Ambas sondas corresponden a LIM-03 y R3. Se pueden repetir con
`python -m pytest -q tests/test_core43.py -k documenta_limites`.
Si el control empieza a detectar una de ellas, corresponde actualizar la
sonda y el registro de limitaciones junto con la mitigación.
