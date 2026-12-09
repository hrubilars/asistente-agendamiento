import { useEffect, useState } from 'react'
import { consultarAsistente, obtenerSalud } from './api/cliente.js'
import './App.css'

const MENSAJES = {
  comprobando: 'Comprobando conexión con la API…',
  disponible: 'API disponible',
  error: 'No se pudo conectar con la API',
}

function App() {
  // Todas las preguntas de esta página comparten un identificador.
  // Recargar o abrir otra pestaña inicia una conversación nueva.
  const [idSesion] = useState(() => crypto.randomUUID())

  // Cada estado representa una parte de lo que vemos en pantalla.
  const [estado, setEstado] = useState('comprobando')
    // Se obtiene del backend: no lo deducimos del texto de la respuesta.
  const [modo, setModo] = useState(null)
  const [pregunta, setPregunta] = useState('')
  const [consultando, setConsultando] = useState(false)
  const [turnos, setTurnos] = useState([])
  const [error, setError] = useState('')

  // Comprobamos la conexión cuando se monta el componente.
  useEffect(() => {
    let activo = true

    async function comprobarConexion() {
      try {
        const datos = await obtenerSalud()

        if (activo) {
          setModo(datos.modo_rag)
          setEstado('disponible')
        }
      } catch {
        if (activo) setEstado('error')
      }
    }

    comprobarConexion()

    // Evita actualizar el componente si ya dejó de estar montado.
    return () => {
      activo = false
    }
  }, [])

  async function enviarConsulta(evento) {
    // El formulario se procesa con JavaScript, sin recargar la página.
    evento.preventDefault()

    if (consultando) return

    setConsultando(true)
    setError('')
    const texto = pregunta.trim()

    try {
      const datos = await consultarAsistente(texto, idSesion)
      // Cada respuesta conserva las fuentes que respaldan ese turno.
      // Si falla la petición, la pregunta queda escrita para reintentar.
      setTurnos((anteriores) => [...anteriores, { pregunta: texto, ...datos }])
      setPregunta('')
    } catch (fallo) {
      setError(fallo.message)
    } finally {
      // Se ejecuta tanto si la consulta funciona como si falla.
      setConsultando(false)
    }
  }

  const longitud = pregunta.trim().length
  const preguntaValida = longitud >= 3 && longitud <= 500

  return (
    <main className="pantalla">
      <section className="tarjeta" aria-labelledby="titulo">
        <p className="etiqueta">
          Asistente para profesionales independientes
        </p>

        <h1 id="titulo">Atención y agendamiento</h1>

        <p>
          Consulta servicios y condiciones con información respaldada
          por los documentos del profesional.
        </p>

                <div>
          <p className={`estado estado--${estado}`} role="status">
            {MENSAJES[estado]}
          </p>

          {estado === 'disponible' && (
            <p
              className={`estado ${
                modo === 'simulado'
                  ? 'estado--simulado'
                  : 'estado--disponible'
              }`}
              role="status"
            >
              {modo === 'simulado'
                ? 'MODO DE PRUEBA: búsqueda y modelo simulados. No se utiliza Gemini.'
                : 'MODO REAL: consultas documentales con Chroma y Gemini.'}
            </p>
          )}
        </div>

        <details className="nota">
          <summary>Cómo solicitar una hora</summary>
          <p>Consulta primero qué horarios están disponibles:</p>
          <p><code>Disponibilidad: servicio | AAAA-MM-DD</code></p>
          <p>Elige un horario y usa un contacto ficticio para la prueba:</p>
          <p><code>Solicitar hora: servicio | AAAA-MM-DD | HH:MM | contacto</code></p>
          <p>Tu solicitud queda pendiente hasta que el profesional la revise.</p>
        </details>

        <div role="log" aria-label="Conversación">
          {turnos.map((turno, indiceTurno) => (
            <section key={indiceTurno} className="resultado">
              <h2>Tu pregunta</h2>
              <p className="texto-respuesta">{turno.pregunta}</p>
              <h3>Respuesta</h3>

              {/* React muestra texto sin interpretarlo como código HTML. */}
              <p className="texto-respuesta">{turno.respuesta}</p>

              {turno.fuentes.length > 0 ? (
                <>
                  <h3>Documentos citados</h3>
                  <ul className="fuentes">
                    {turno.fuentes.map((fuente, indice) => (
                      <li key={`${fuente}-${indice}`}>{fuente}</li>
                    ))}
                  </ul>
                </>
              ) : (
                <p className="nota">
                  Esta respuesta no incluye fuentes citadas.
                </p>
              )}
            </section>
          ))}
        </div>

        <form onSubmit={enviarConsulta} className="formulario">
          <label htmlFor="pregunta">¿Qué necesitas saber?</label>

          {/* El estado conserva lo escrito y actualiza la pantalla. */}
          <textarea
            id="pregunta"
            value={pregunta}
            onChange={(evento) => setPregunta(evento.target.value)}
            placeholder="¿Qué servicios ofrece el profesional?"
            rows={4}
            maxLength={500}
            required
            disabled={consultando}
            aria-describedby="ayuda-pregunta"
          />

          <p id="ayuda-pregunta" className="nota">
            Entre 3 y 500 caracteres. {longitud}/500.
            Puedes hacer preguntas sobre el último servicio mencionado.
            Recarga la página para iniciar otra conversación.
          </p>

          {/* Bloqueamos otro envío mientras esperamos la respuesta. */}
          <button
            type="submit"
              disabled={
              consultando || !preguntaValida || estado !== 'disponible'
            }
          >
            {consultando ? 'Consultando…' : 'Consultar'}
          </button>
        </form>

        <div aria-live="polite" aria-busy={consultando}>
          {consultando && (
            <p role="status">
              Buscando información y preparando la respuesta…
            </p>
          )}

          {error && (
            <p className="estado estado--error" role="alert">
              {error}
            </p>
          )}

        </div>
      </section>
    </main>
  )
}

export default App