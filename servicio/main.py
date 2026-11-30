"""Expone el asistente documental mediante una API HTTP."""

from fastapi import FastAPI

from servicio import logica
from servicio.esquemas import Consulta, Respuesta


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
)


@app.get(
    "/salud",
    tags=["sistema"],
    summary="Comprobar que el servicio está funcionando",
)
def salud():
    """Comprueba que la API responde, sin consultar Chroma ni Gemini."""
    # Esta respuesta confirma el funcionamiento del servidor HTTP.
    # No garantiza que la clave, el índice o el proveedor estén disponibles.
    return {"estado": "ok"}


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar los documentos del profesional",
)
def consultar(consulta: Consulta):
    """Devuelve una respuesta documental y las fuentes que cita."""
    # FastAPI convierte el JSON recibido en una instancia de Consulta.
    # La lógica existente se encarga de recuperar y generar la respuesta.
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)