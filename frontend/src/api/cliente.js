// Vite dirige las llamadas /api hacia nuestro backend.
// Así evitamos escribir direcciones del servidor en cada componente.
const BASE = '/api'

// Esta comprobación solo verifica que el servidor HTTP responde.
// No consulta documentos ni realiza llamadas a Gemini.
export async function obtenerSalud(base = BASE) {
  const respuesta = await fetch(`${base}/salud`, {
    signal: AbortSignal.timeout(5000),
  })

  if (!respuesta.ok) {
    throw new Error(`La API respondió HTTP ${respuesta.status}.`)
  }

  const datos = await respuesta.json()

  if (datos.estado !== 'ok') {
    throw new Error('La API devolvió un estado de salud inesperado.')
  }
    // No permitimos presentar un servicio cuyo modo desconocemos.
  if (!['real', 'simulado'].includes(datos.modo_rag)) {
    throw new Error('La API no informó un modo de ejecución válido.')
  }
  return datos
}

export const PREGUNTA_MINIMA = 3
export const PREGUNTA_MAXIMA = 500

export function longitudPregunta(pregunta) {
  // FastAPI cuenta puntos de código. length en JavaScript cuenta unidades
  // UTF-16 y puede sumar dos por un solo emoji.
  return Array.from(pregunta.trim()).length
}

export function preguntaTieneLongitudValida(longitud) {
  return longitud >= PREGUNTA_MINIMA && longitud <= PREGUNTA_MAXIMA
}

// Envía una pregunta y devuelve la respuesta documental del backend.
export async function consultarAsistente(pregunta, idSesion, base = BASE, signal) {
  // Eliminamos espacios exteriores antes de validar y enviar.
  const texto = pregunta.trim()

  if (!preguntaTieneLongitudValida(longitudPregunta(texto))) {
    throw new Error(`Escribe una pregunta de entre ${PREGUNTA_MINIMA} y ${PREGUNTA_MAXIMA} caracteres.`)
  }

  let respuesta

  try {
    respuesta = await fetch(`${base}/consultas`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      // FastAPI usa session_id para recordar el servicio entre consultas.
      body: JSON.stringify({ pregunta: texto, session_id: idSesion }),

      // La búsqueda y la generación tardan más que comprobar /salud.
      // Este límite detiene la espera del navegador; no garantiza
      // cancelar una generación que ya comenzó en el servidor.
      signal: signal
        ? AbortSignal.any([signal, AbortSignal.timeout(120000)])
        : AbortSignal.timeout(120000),
    })
  } catch (error) {
    if (signal?.aborted) throw error
    if (error.name === 'TimeoutError') {
      throw new Error(
        'La consulta superó el tiempo de espera. Intenta más tarde.',
      )
    }

    throw new Error(
      'No se pudo conectar con el servicio. Revisa que la API esté encendida.',
    )
  }

  // Un proxy o servidor puede devolver un error que no sea JSON.
  // En ese caso mostramos un mensaje controlado.
  const datos = await respuesta.json().catch(() => null)

  if (!respuesta.ok) {
    const mensaje =
      typeof datos?.mensaje === 'string'
        ? datos.mensaje
        : 'No se pudo completar la consulta.'

    throw new Error(`${mensaje} (HTTP ${respuesta.status})`)
  }

  // Comprobamos el contrato antes de mostrar información.
  if (
    typeof datos?.respuesta !== 'string' ||
    !datos.respuesta.trim() ||
    !Array.isArray(datos.fuentes) ||
    !datos.fuentes.every((fuente) => typeof fuente === 'string')
  ) {
    throw new Error('El servicio devolvió una respuesta con formato inesperado.')
  }

  return datos
}