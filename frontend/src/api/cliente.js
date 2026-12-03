// Todas las llamadas del frontend al backend pasarán por este módulo.
// Durante el desarrollo, Vite reenvía /api hacia nuestra API de Docker.
const BASE = '/api'

export async function obtenerSalud() {
  // Limitamos la espera para que la pantalla no quede comprobando
  // indefinidamente cuando la API no responde.
  const respuesta = await fetch(`${BASE}/salud`, {
    signal: AbortSignal.timeout(5000),
  })

  // fetch no lanza un error automáticamente ante un HTTP 404 o 500.
  // Por eso comprobamos explícitamente el resultado HTTP.
  if (!respuesta.ok) {
    throw new Error(`La API respondió HTTP ${respuesta.status}.`)
  }

  // Convertimos el cuerpo JSON en un objeto de JavaScript.
  const datos = await respuesta.json()

  // Comprobamos el contrato que esperamos del endpoint de salud.
  if (datos.estado !== 'ok') {
    throw new Error('La API devolvió un estado de salud inesperado.')
  }

  return datos
}