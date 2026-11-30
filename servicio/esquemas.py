"""Define los datos de entrada y salida de la API del asistente."""

from pydantic import BaseModel, Field


class Consulta(BaseModel):
    """Representa la pregunta que una aplicación envía al asistente."""

    # FastAPI utilizará este campo para leer el cuerpo JSON.
    # La descripción y el ejemplo aparecerán automáticamente en /docs.
    pregunta: str = Field(
        description="Pregunta del usuario sobre los servicios o políticas del profesional.",
        examples=["¿Cuánto cuesta la sesión familiar y cuánto dura?"],
    )


class Respuesta(BaseModel):
    """Representa la respuesta documental que devolverá la API."""

    # Conservamos el texto generado, incluidos sus números de cita.
    respuesta: str = Field(
        description="Respuesta del asistente, con citas cuando existe información.",
    )

    # Aquí devolveremos las rutas de los documentos citados.
    # Si el asistente se abstiene por falta de información, será [].
    fuentes: list[str] = Field(
        description="Documentos citados que respaldan la respuesta.",
    )