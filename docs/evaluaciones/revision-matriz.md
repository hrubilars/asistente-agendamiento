# Revisión de la matriz de consultas

Fecha: 4 de diciembre de 2026.

## Corrida de referencia

Ejecuté los cuatro casos contra FastAPI en memoria, con el RAG
simulado. Los cuatro pasaron.

## Cambios deliberados

- Modifiqué en memoria el estado esperado de MP-01. MAT-4 detectó que
  la huella de esa copia ya no coincidía con la del registro.
- Subí de 500 a 501 caracteres el límite de la pregunta en un proceso
  de prueba. MP-03 recibió HTTP 200 cuando esperaba 422. Los otros tres
  casos siguieron pasando.
- Volví a ejecutar la matriz con el contrato original. MP-03 devolvió
  HTTP 422 y el resultado volvió a 4 de 4.

## Alcance

Estos casos cubren consultas documentales y validación de entradas.
En MAT-3 sigue pendiente la cobertura de disponibilidad, solicitudes,
aprobación y memoria por sesión (RF-02 a RF-05).