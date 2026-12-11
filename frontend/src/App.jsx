import { useEffect, useId, useRef, useState } from 'react'
import {
  consultarAsistente, longitudPregunta, obtenerSalud,
  PREGUNTA_MAXIMA, PREGUNTA_MINIMA, preguntaTieneLongitudValida,
} from './api/cliente.js'
import './App.css'

const MENSAJES = {
  comprobando: 'Comprobando conexión con la API…',
  disponible: 'API disponible',
  error: 'No se pudo conectar con la API',
}

const PROFESIONALES = {
  fotografia: {
    nombre: 'Fotografía',
    detalle: 'Consulta por sesiones familiares y retratos profesionales.',
    base: '/api',
    sugerencias: ['¿Cuánto cuesta la sesión familiar?', '¿Cuánto dura un retrato profesional?'],
  },
  profesor: {
    nombre: 'Profesor particular',
    detalle: 'Pregunta por clases individuales, modalidad y horarios.',
    base: '/api-profesor',
    sugerencias: ['¿Cuánto dura la clase individual?', '¿Cuál es la modalidad de las clases?'],
  },
}

// Si se usa el despliegue anterior con profesor como perfil principal,
// solo se muestra ese chat y se sigue usando la ruta histórica.
const PERFILES = import.meta.env.VITE_PERFIL_PRINCIPAL === 'profesor'
  ? [['profesor', { ...PROFESIONALES.profesor, base: '/api' }]]
  : Object.entries(PROFESIONALES)

function ChatProfesional({ profesional, volver }) {
  const id = useId()
  const consultaActiva = useRef(null)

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
        const datos = await obtenerSalud(profesional.base)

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
      consultaActiva.current?.abort()
    }
  }, [profesional.base])

  async function enviarConsulta(evento) {
    // El formulario se procesa con JavaScript, sin recargar la página.
    evento.preventDefault()

    if (consultando) return

    const control = new AbortController()
    consultaActiva.current = control
    setConsultando(true)
    setError('')
    const texto = pregunta.trim()

    try {
      const datos = await consultarAsistente(texto, idSesion, profesional.base, control.signal)
      if (control.signal.aborted) return
      // Cada respuesta conserva las fuentes que respaldan ese turno.
      // Si falla la petición, la pregunta queda escrita para reintentar.
      setTurnos((anteriores) => [...anteriores, { pregunta: texto, ...datos }])
      setPregunta('')
    } catch (fallo) {
      if (!control.signal.aborted) setError(fallo.message)
    } finally {
      // Se ejecuta tanto si la consulta funciona como si falla.
      if (consultaActiva.current === control) {
        consultaActiva.current = null
        setConsultando(false)
      }
    }
  }

  const longitud = longitudPregunta(pregunta)
  const preguntaValida = preguntaTieneLongitudValida(longitud)

  return (
    <main className="pantalla">
      <section className="tarjeta" aria-labelledby={`${id}-titulo`}>
        <p className="etiqueta">
          Asistente para profesionales independientes
        </p>

        <button type="button" className="boton-secundario" onClick={() => {
          consultaActiva.current?.abort()
          volver()
        }}>Cambiar profesional</button>
        <h1 id={`${id}-titulo`}>Asistente de {profesional.nombre}</h1>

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

        {turnos.length === 0 && (
          <div className="preguntas-sugeridas" aria-label="Preguntas sugeridas">
            {profesional.sugerencias.map((sugerencia) => (
              <button key={sugerencia} type="button" className="boton-secundario"
                disabled={consultando} onClick={() => setPregunta(sugerencia)}>
                {sugerencia}
              </button>
            ))}
          </div>
        )}

        <form onSubmit={enviarConsulta} className="formulario">
          <label htmlFor={`${id}-pregunta`}>¿Qué necesitas saber?</label>

          {/* El estado conserva lo escrito y actualiza la pantalla. */}
          <textarea
            id={`${id}-pregunta`}
            value={pregunta}
            onChange={(evento) => setPregunta(evento.target.value)}
            placeholder="¿Qué servicios ofrece el profesional?"
            rows={4}
            required
            disabled={consultando}
            aria-describedby={`${id}-ayuda`}
          />

          <p id={`${id}-ayuda`} className="nota">
            Entre {PREGUNTA_MINIMA} y {PREGUNTA_MAXIMA} caracteres.
            {' '}{longitud}/{PREGUNTA_MAXIMA}.
            {longitud > PREGUNTA_MAXIMA && ' Acorta la pregunta para poder enviarla.'}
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

function App() {
  const [seleccion, setSeleccion] = useState(null)
  const [visitados, setVisitados] = useState([])

  function abrirChat(perfil) {
    setVisitados((anteriores) => anteriores.includes(perfil) ? anteriores : [...anteriores, perfil])
    setSeleccion(perfil)
  }

  return <>
    <div hidden={seleccion !== null}>
      <main className="pantalla">
        <section className="tarjeta portada" aria-labelledby="titulo-portada">
          <h1 id="titulo-portada">¿Con quién quieres hablar?</h1>
          <p>Elige un perfil para consultar sus servicios o pedir una hora.</p>
          <div className="perfiles">
            {PERFILES.map(([perfil, profesional]) => (
              <article className="perfil" key={perfil}>
                <h2>{profesional.nombre}</h2>
                <p>{profesional.detalle}</p>
                <button type="button" className="boton-perfil"
                  aria-label={`Abrir chat: ${profesional.nombre}`}
                  onClick={() => abrirChat(perfil)}>
                  Abrir chat
                </button>
              </article>
            ))}
          </div>
        </section>
      </main>
    </div>
    {/* Cada chat conserva su sesión y sus mensajes al volver a la portada. */}
    {PERFILES.filter(([perfil]) => visitados.includes(perfil)).map(([perfil, profesional]) => (
      <div key={perfil} hidden={seleccion !== perfil}>
        <ChatProfesional profesional={profesional} volver={() => setSeleccion(null)} />
      </div>
    ))}
  </>
}

export default App
