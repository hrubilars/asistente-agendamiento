"""Operaciones de agenda disponibles para el asistente de atención."""

from datetime import date

from langchain_core.tools import StructuredTool
from pydantic import BaseModel, ConfigDict, Field

from servicio import agenda
from servicio.esquemas import Disponibilidad, EstadoSolicitud, SolicitudHora


class ConsultaDisponibilidad(BaseModel):
    """Datos que necesita la herramienta para buscar un cupo."""

    model_config = ConfigDict(str_strip_whitespace=True)

    servicio: str = Field(min_length=1, max_length=128)
    fecha: date


def consultar_horarios(servicio: str, fecha: date):
    """Consulta el horario real del servicio en una fecha de la agenda."""
    resultado = agenda.horarios_disponibles(servicio, fecha)
    if resultado is None:
        return {"error": "El servicio no figura en el catálogo del perfil activo."}

    nombre, horarios = resultado
    return Disponibilidad(servicio=nombre, fecha=fecha, horarios=horarios).model_dump(
        mode="json"
    )


def solicitar_hora(**datos):
    """Registra una solicitud pendiente para el horario elegido por el cliente."""
    solicitud = SolicitudHora.model_validate(datos)
    resultado = agenda.crear_solicitud(solicitud)
    if resultado is None:
        return {"error": "El horario solicitado no está disponible."}

    # La respuesta pública conserva el identificador y el estado.
    # Así el asistente recibe el resultado de SQLite sin el contacto.
    return EstadoSolicitud.model_validate(resultado).model_dump(mode="json")


def crear_herramientas_agenda():
    """Expone las operaciones que puede pedir el cliente al asistente."""
    return [
        StructuredTool.from_function(
            consultar_horarios,
            args_schema=ConsultaDisponibilidad,
            return_direct=True,
        ),
        StructuredTool.from_function(
            solicitar_hora,
            args_schema=SolicitudHora,
            return_direct=True,
        ),
    ]
