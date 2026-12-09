from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Consulta(BaseModel):
    """Define qué preguntas puede recibir la API."""

    # Elimina los espacios del principio y del final antes de
    # comprobar la longitud. Así, "   " no cuenta como pregunta.
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        # Estas restricciones se comprueban antes de ejecutar
        # el endpoint: una entrada inválida produce HTTP 422.
        min_length=3,
        max_length=500,
        description=(
            "Pregunta sobre los servicios o políticas del profesional. "
            "Debe contener entre 3 y 500 caracteres."
        ),
        examples=[
            "¿Cuánto cuesta la sesión familiar y cuánto dura?"
        ],
    )
    # Dos clientes pueden preguntar por servicios distintos al mismo tiempo.
    # El identificador permite asociar cada seguimiento con su conversación.
    # Es opcional porque la interfaz actual también envía preguntas sueltas.
    session_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=128,
        description="Identificador que el cliente reutiliza durante una conversación.",
    )


class Respuesta(BaseModel):
    """Define la estructura de una respuesta correcta del asistente."""

    respuesta: str = Field(
        description=(
            "Respuesta del asistente, con citas cuando existe "
            "información que la respalda."
        ),
    )

    # Si los documentos no permiten responder, el asistente se
    # abstiene y devuelve esta lista vacía.
    fuentes: list[str] = Field(
        description=(
            "Documentos citados que respaldan la respuesta. "
            "Lista vacía cuando no hay información suficiente."
        ),
    )

class ErrorRespuesta(BaseModel):
    """Describe el formato común de los errores HTTP."""

    codigo: int = Field(
        description="Código HTTP del error.",
        examples=[404],
    )

    mensaje: str = Field(
        description="Explicación del error para quien consume la API.",
        examples=["No se encontró el recurso solicitado."],
    )


class CampoInvalido(BaseModel):
    """Identifica un campo que incumple una regla de validación."""

    campo: str = Field(
        description="Ubicación del campo que presenta el problema.",
        examples=["body.pregunta"],
    )

    mensaje: str = Field(
        description="Descripción de la regla incumplida.",
    )


class ErrorValidacion(ErrorRespuesta):
    """Amplía el error común con los campos que deben corregirse."""

    # Hereda codigo y mensaje de ErrorRespuesta y añade
    # el detalle que devuelve nuestro manejador de validación.
    campos: list[CampoInvalido] = Field(
        description="Lista de campos que no superaron la validación.",
    )


class Disponibilidad(BaseModel):
    """Horarios libres de un servicio en la fecha solicitada."""

    servicio: str
    fecha: date
    horarios: list[time]


class SolicitudHora(BaseModel):
    """Datos requeridos para pedir un horario publicado."""

    model_config = ConfigDict(str_strip_whitespace=True)

    servicio: str = Field(min_length=1, max_length=128)
    fecha: date
    hora: time
    contacto: str = Field(min_length=1, max_length=200)

    @field_validator("hora")
    @classmethod
    def validar_hora_local(cls, hora):
        """La agenda guarda horas locales con precisión de minutos."""
        if hora.tzinfo is not None or hora.second or hora.microsecond:
            raise ValueError("Usa una hora local en formato HH:MM.")
        return hora


class EstadoSolicitud(BaseModel):
    """Información que se puede consultar con el identificador."""

    id: str
    servicio: str
    fecha: date
    hora: time
    estado: str


class DecisionSolicitud(BaseModel):
    """Decisión que puede tomar el profesional sobre una solicitud."""

    decision: Literal["aprobar", "rechazar"]
