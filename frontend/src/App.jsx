import { useEffect, useState } from 'react'
import { consultarAsistente, obtenerSalud } from './api/cliente.js'
import './App.css'

const MENSAJES = {
  comprobando: 'Comprobando conexión con la API…',
  disponible: 'API disponible',
  error: 'No se pudo conectar con la API',
}

function App() {
  // Cada estado representa una parte de lo que vemos en pantalla.
  const [estado, setEstado] = useState('comprobando')
  const [pregunta, setPregunta] = useState('')
  const [consultando, setConsultando] = useState(false)
  const [resultado, setResultado] = useState(null)
  const [error, setError] = useState('')

  // Comprobamos la conexión cuando se monta el componente.
  useEffect(() => {
    let activo = true

    async function comprobarConexion() {
      try {
        await obtenerSalud()
        if (activo) setEstado('disponible')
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
    setResultado(null)

    try {
      const datos = await consultarAsistente(pregunta)
      setResultado(datos)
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

        <p className={`estado estado--${estado}`} role="status">
          {MENSAJES[estado]}
        </p>

        <p className="nota">
          Ejemplo actual: servicios de fotografía. Esta versión no
          consulta disponibilidad ni registra o confirma reservas.
        </p>

        <form onSubmit={enviarConsulta} className="formulario">
          <label htmlFor="pregunta">¿Qué necesitas saber?</label>

          {/* El estado conserva lo escrito y actualiza la pantalla. */}
          <textarea
            id="pregunta"
            value={pregunta}
            onChange={(evento) => setPregunta(evento.target.value)}
            placeholder="¿Cuánto cuesta la sesión familiar y cuánto dura?"
            rows={4}
            maxLength={500}
            required
            disabled={consultando}
            aria-describedby="ayuda-pregunta"
          />

          <p id="ayuda-pregunta" className="nota">
            Entre 3 y 500 caracteres. {longitud}/500.
            Cada consulta se procesa de forma independiente.
          </p>

          {/* Bloqueamos otro envío mientras esperamos la respuesta. */}
          <button
            type="submit"
            disabled={consultando || !preguntaValida}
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

          {resultado && (
            <section className="resultado" aria-labelledby="titulo-respuesta">
              <h2 id="titulo-respuesta">Respuesta</h2>

              {/* React muestra texto sin interpretarlo como código HTML. */}
              <p className="texto-respuesta">{resultado.respuesta}</p>

              {resultado.fuentes.length > 0 ? (
                <>
                  <h3>Documentos citados</h3>
                  <ul className="fuentes">
                    {resultado.fuentes.map((fuente, indice) => (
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
          )}
        </div>
      </section>
    </main>
  )
}

export default App