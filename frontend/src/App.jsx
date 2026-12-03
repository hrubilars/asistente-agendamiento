import { useEffect, useState } from 'react'
import { obtenerSalud } from './api/cliente.js'
import './App.css'

// Los textos se definen fuera del componente porque son constantes.
const MENSAJES = {
  comprobando: 'Comprobando conexión con la API…',
  disponible: 'API disponible',
  error: 'No se pudo conectar con la API',
}

function App() {
  // useState conserva el estado de la pantalla.
  // Al cambiarlo, React actualiza lo que ve el usuario.
  const [estado, setEstado] = useState('comprobando')

  // useEffect inicia la consulta cuando aparece este componente.
  useEffect(() => {
    // Evita actualizar una pantalla que ya fue retirada.
    let activo = true

    async function comprobarConexion() {
      try {
        await obtenerSalud()

        if (activo) {
          setEstado('disponible')
        }
      } catch {
        if (activo) {
          setEstado('error')
        }
      }
    }

    comprobarConexion()

    // React ejecuta esta limpieza al retirar el componente.
    return () => {
      activo = false
    }
  }, [])

  return (
    <main className="pantalla">
      <section className="tarjeta" aria-labelledby="titulo">
        <p className="etiqueta">Asistente para profesionales independientes</p>

        <h1 id="titulo">Atención y agendamiento</h1>

        <p>
          Consulta servicios y condiciones con información respaldada
          por los documentos del profesional.
        </p>

        {/* role="status" comunica los cambios a lectores de pantalla. */}
        <p className={`estado estado--${estado}`} role="status">
          {MENSAJES[estado]}
        </p>

        <p className="nota">
          Esta comprobación confirma la conexión HTTP.
          Las consultas documentales se incorporan en el siguiente paso.
        </p>
      </section>
    </main>
  )
}

export default App