# Defensa técnica del Gate 3

## 0:00–1:00 · Problema y alcance

El asistente está pensado para profesionales independientes que reciben consultas repetidas sobre sus servicios y coordinan horas por chat. En esta entrega uso dos perfiles de demostración, fotografía y profesor particular. El cliente puede consultar información, revisar cupos y enviar una solicitud. El profesional conserva la decisión de aprobarla.

## 1:00–2:00 · Arquitectura

Mostrar el diagrama mientras explico el recorrido. React envía la consulta a FastAPI a través de Nginx. Las preguntas documentales pasan por el RAG, que recupera evidencia y devuelve citas. Las operaciones de agenda consultan SQLite mediante herramientas. Docker Compose permite levantar el conjunto y persistir el índice, la agenda y los registros.

## 2:00–6:00 · Demostración

Usar el perfil profesor en modo simulado con una agenda de demostración limpia. Abrir el chat y dejar preparada la consola para la decisión del profesional, con la clave cargada fuera de pantalla.

| Paso | Acción | Qué mostrar |
|---|---|---|
| 01 | Consultar la salud de la API. | HTTP 200 y modo simulado. |
| 02 | Preguntar cuánto dura la clase individual. | 60 minutos y la cita de su ficha. |
| 03 | Preguntar «¿Hay disponibilidad para clases individuales el 10 de diciembre de 2026?». | El cupo de las 10:00. |
| 04 | Enviar «Quiero solicitar una hora para la clase individual el 10 de diciembre de 2026 a las 10:00. Mi correo es demo@example.invalid.». | El identificador permite consultar el estado pendiente. |
| 05 | Intentar aprobar sin clave. | HTTP 403 y la solicitud sigue pendiente. |
| 06 | Aprobar con la clave del profesional y repetir la misma pregunta de disponibilidad. | Solicitud confirmada y cupo retirado. |
| 07 | Preguntar por la dirección exacta del profesor. | Abstención y lista de fuentes vacía. |

Si falla el entorno, señalar en qué paso ocurrió y mostrar el [respaldo del ensayo local](demo_respaldo.md). Ese respaldo se generó con FastAPI y SQLite temporal.

## 6:00–7:15 · Seguridad y evidencia

Explicar que las expresiones regulares se aplican tanto a las preguntas como a los fragmentos recuperados y cubren patrones conocidos de inyección. El RAG valida las citas y el respaldo de precios y duraciones. Para la agenda, mostrar el resultado de la prueba de concurrencia. Dos aprobaciones para el mismo horario dejaron una sola reserva confirmada.

En la prueba con el modelo real, nueve respuestas válidas tardaron menos de 60 segundos. Ocho de las nueve preguntas con fuente esperada cumplieron y la pregunta sin evidencia se abstuvo correctamente. La comparación parcial quedó registrada junto con los demás resultados.

## 7:15–8:00 · Cierre y límites

El recorrido quedó probado desde una consulta hasta una decisión autorizada. La agenda usa datos ficticios. La disponibilidad y la solicitud se pueden expresar en lenguaje natural. La solicitud lleva todos los datos en un mismo mensaje. Cerrar mostrando el registro de ejecución y la evidencia del ensayo de instalación limpia.

## Diapositivas

1. Problema, usuario y alcance.
2. Arquitectura y recorrido de una consulta.
3. Demostración en vivo.
4. Seguridad, evidencia y límites.

## Evidencia

- [Ficha de diseño y criterios de aceptación](ficha_diseno_funcional.md)
- [Registro de ejecución](registro_ejecucion.md)
- [Matriz de pruebas](matriz_pruebas.md)
- [Matriz de riesgos](matriz-riesgos.md)
