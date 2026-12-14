import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from seguridad_rag import PreguntaBloqueada


logger = logging.getLogger(__name__)


class RAGNoDisponible(RuntimeError):
    """Indica que falta un prerrequisito conocido del RAG real."""


async def error_rag_no_disponible(
    request: Request,
    error: RAGNoDisponible,
) -> JSONResponse:
    """Devuelve únicamente el mensaje de instalación definido por el servicio."""
    return JSONResponse(
        status_code=503,
        content={"codigo": 503, "mensaje": str(error)},
    )


async def error_http(
    request: Request,
    error: HTTPException,
) -> JSONResponse:
    """Da un formato común a los errores HTTP del servicio."""

    # Usamos mensajes controlados para evitar devolver detalles
    # internos que pudieran estar incluidos en la excepción.
    mensajes = {
        400: "La solicitud no es válida.",
        401: "Se requiere autenticación.",
        403: "No tienes permiso para realizar esta operación.",
        404: "No se encontró el recurso solicitado.",
        405: "El método no está permitido para esta ruta.",
        409: "El horario no está disponible o la solicitud ya fue resuelta.",
        429: "Se alcanzó un límite de solicitudes.",
        503: "El servicio no está disponible temporalmente.",
    }

    return JSONResponse(
        status_code=error.status_code,
        content={
            "codigo": error.status_code,
            "mensaje": mensajes.get(
                error.status_code,
                "No se pudo completar la solicitud.",
            ),
        },
        # Conservamos encabezados relevantes, como Allow cuando
        # se utiliza un método HTTP no permitido.
        headers=error.headers,
    )


async def error_validacion(
    request: Request,
    error: RequestValidationError,
) -> JSONResponse:
    """Informa qué campos incumplen las reglas de entrada."""

    # Extraemos únicamente ubicación y descripción del problema.
    # No devolvemos el valor recibido ni el cuerpo de la petición.
    campos = [
        {
            "campo": ".".join(str(parte) for parte in detalle["loc"]),
            "mensaje": detalle["msg"],
        }
        for detalle in error.errors()
    ]

    return JSONResponse(
        status_code=422,
        content={
            "codigo": 422,
            "mensaje": "La solicitud contiene datos inválidos.",
            "campos": campos,
        },
    )


async def error_pregunta_bloqueada(
    request: Request,
    error: PreguntaBloqueada,
) -> JSONResponse:
    """Informa el bloqueo sin repetir el contenido ingresado."""
    return JSONResponse(
        status_code=400,
        content={
            "codigo": 400,
            "mensaje": (
                "La consulta fue bloqueada por el filtro de seguridad. "
                "Reformula tu pregunta."
            ),
        },
    )


async def error_interno(
    request: Request,
    error: Exception,
) -> JSONResponse:
    """Devuelve un mensaje seguro ante un fallo no controlado."""

    # Registramos el tipo de error, sin imprimir su mensaje,
    # la pregunta del usuario ni posibles credenciales.
    logger.error(
        "Error interno durante una petición %s: %s",
        request.method,
        type(error).__name__,
    )

    return JSONResponse(
        status_code=500,
        content={
            "codigo": 500,
            "mensaje": "No se pudo completar la operación.",
        },
    )


def registrar(app: FastAPI) -> None:
    """Conecta los manejadores de errores con la aplicación."""

    app.add_exception_handler(HTTPException, error_http)
    app.add_exception_handler(
        RequestValidationError,
        error_validacion,
    )
    app.add_exception_handler(PreguntaBloqueada, error_pregunta_bloqueada)
    app.add_exception_handler(RAGNoDisponible, error_rag_no_disponible)
    app.add_exception_handler(Exception, error_interno)