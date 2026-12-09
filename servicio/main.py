"""Expone el asistente documental mediante una API HTTP."""

from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, Respuesta

from servicio.errores import registrar

from servicio.esquemas import (
    Consulta,
    ErrorRespuesta,
    ErrorValidacion,
    Respuesta,
)


# Crear la aplicación no inicializa el índice ni el modelo.
# FastAPI genera la documentación a partir de estas definiciones.
app = FastAPI(
    title="Asistente para profesionales independientes",
    version="0.1.0",
    description=(
        "Responde consultas sobre servicios y políticas "
        "utilizando documentos y fuentes citadas. "
        "Esta versión no consulta disponibilidad ni gestiona reservas."
    ),
        # Estos errores pueden producirse al llamar rutas inexistentes
    # o utilizar un método que la ruta no admite.
    responses={
        404: {
            "model": ErrorRespuesta,
            "description": "No se encontró el recurso solicitado.",
        },
        405: {
            "model": ErrorRespuesta,
            "description": "El método HTTP no está permitido.",
        },
    },
)

# Aplicar el mismo formato de error a todas las rutas.
registrar(app)

@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar que el servicio está funcionando",
)
def salud():
    """Comprueba que la API responde, sin consultar Chroma ni Gemini."""
    # Esta respuesta confirma el funcionamiento del servidor HTTP.
    # No garantiza que la clave, el índice o el proveedor estén disponibles.
    # Informa el modo configurado sin inicializar el índice o el modelo.
    # "ok" sigue comprobando únicamente que el servidor HTTP responde.
    return {
        "estado": "ok",
        "modo_rag": logica.modo_rag(),
    }


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar información del profesional",
    responses={
        # Sustituye en la documentación el error 422 predeterminado
        # por el formato que realmente devuelve nuestro servicio.
        422: {
            "model": ErrorValidacion,
            "description": "La pregunta incumple las reglas de entrada.",
        },
        500: {
            "model": ErrorRespuesta,
            "description": "No se pudo completar la operación.",
        },
    },
)

def consultar(consulta: Consulta):
    """Devuelve una respuesta documental y las fuentes que cita."""
    # FastAPI convierte el JSON recibido en una instancia de Consulta.
    # La lógica existente se encarga de recuperar y generar la respuesta.
    if consulta.session_id is None:
        texto, fuentes = logica.responder(consulta.pregunta)
    else:
        texto, fuentes = logica.responder(consulta.pregunta, consulta.session_id)
    return Respuesta(respuesta=texto, fuentes=fuentes)