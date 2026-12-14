"""Expone el asistente documental mediante una API HTTP."""

import os
from datetime import date
from hmac import compare_digest
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Query

from servicio import agenda, logica

from servicio.errores import registrar

from servicio.esquemas import (
    Consulta,
    DecisionSolicitud,
    Disponibilidad,
    ErrorRespuesta,
    ErrorValidacion,
    EstadoSolicitud,
    SolicitudHora,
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
        "También permite consultar horarios disponibles."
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
        400: {
            "model": ErrorRespuesta,
            "description": "La pregunta fue bloqueada por el filtro de entrada.",
        },
        # Sustituye en la documentación el error 422 predeterminado
        # por el formato que realmente devuelve nuestro servicio.
        422: {
            "model": ErrorValidacion,
            "description": "La pregunta incumple las reglas de entrada.",
        },
        503: {
            "model": ErrorRespuesta,
            "description": "Falta configurar Gemini o preparar el índice del perfil.",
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


@app.get(
    "/disponibilidad",
    response_model=Disponibilidad,
    tags=["agenda"],
    summary="Consultar horarios disponibles",
    responses={422: {"model": ErrorValidacion}},
)
def consultar_disponibilidad(
    servicio: Annotated[str, Query(min_length=1, max_length=128)],
    fecha: date,
):
    """Consulta la agenda del perfil activo para una fecha."""
    resultado = agenda.horarios_disponibles(servicio, fecha)
    if resultado is None:
        raise HTTPException(status_code=404)

    nombre, horarios = resultado
    return Disponibilidad(servicio=nombre, fecha=fecha, horarios=horarios)


@app.post(
    "/solicitudes",
    response_model=EstadoSolicitud,
    status_code=201,
    tags=["agenda"],
    responses={422: {"model": ErrorValidacion}, 409: {"model": ErrorRespuesta}},
)
def solicitar_hora(solicitud: SolicitudHora):
    """Recibe una solicitud pendiente para un horario disponible."""
    logica.preparar_registro()
    resultado = agenda.crear_solicitud(solicitud)
    if resultado is None:
        raise HTTPException(status_code=409)
    return resultado


@app.get(
    "/solicitudes/{identificador}",
    response_model=EstadoSolicitud,
    tags=["agenda"],
)
def ver_solicitud(identificador: str):
    """Muestra el estado sin devolver el dato de contacto."""
    resultado = agenda.consultar_solicitud(identificador)
    if resultado is None:
        raise HTTPException(status_code=404)
    return resultado


@app.post(
    "/solicitudes/{identificador}/decision",
    response_model=EstadoSolicitud,
    tags=["agenda"],
    responses={
        403: {"model": ErrorRespuesta},
        409: {"model": ErrorRespuesta},
        422: {"model": ErrorValidacion},
        503: {"model": ErrorRespuesta},
    },
)
def resolver_solicitud(
    identificador: str,
    solicitud: DecisionSolicitud,
    clave: Annotated[str | None, Header(alias="X-Clave-Profesional")] = None,
):
    """Aplica una decisión solo si el profesional presenta su clave."""
    # La clave se configura fuera de Git. Una instancia sin clave
    # puede recibir solicitudes, pero no autoriza decisiones.
    clave_configurada = os.getenv("CLAVE_PROFESIONAL", "")
    if not clave_configurada.strip():
        raise HTTPException(status_code=503)
    if clave is None or not compare_digest(clave.encode(), clave_configurada.encode()):
        raise HTTPException(status_code=403)

    resultado, codigo = agenda.decidir_solicitud(identificador, solicitud.decision)
    if resultado is None:
        raise HTTPException(status_code=codigo)
    return resultado
