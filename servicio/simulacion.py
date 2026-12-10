"""Componentes deterministas para pruebas de integración.

No utilizan Chroma, embeddings ni Gemini.
Sus datos son ejemplos exclusivos para el modo de prueba.
"""

import unicodedata

from langchain_core.documents import Document
from langchain_core.messages import AIMessage

from responder_corpus import SIN_INFORMACION
from src.perfil import CORPUS, PERFIL, RAIZ


def normalizar(texto):
    """Permite reconocer palabras con independencia de tildes y mayúsculas."""
    descompuesto = unicodedata.normalize("NFD", texto.casefold())

    return "".join(
        caracter
        for caracter in descompuesto
        if unicodedata.category(caracter) != "Mn"
    )


# Son datos controlados para probar la integración.
# No sustituyen al corpus documental del modo real.
EJEMPLOS = [
    {
        "id": "simulado-familiar",
        "palabras": ("familia", "familiar"),
        "texto": "La sesión familiar cuesta $55.000 CLP y dura 60 minutos.",
        "fuente": "docs/corpus/sesion-familiar.md",
    },
    {
        "id": "simulado-retrato",
        "palabras": ("retrato",),
        "texto": "El retrato profesional cuesta $35.000 CLP y dura 45 minutos.",
        "fuente": "docs/corpus/retrato-profesional.md",
    },
    {
        "id": "simulado-cancelacion",
        "palabras": ("cancelar", "cancelacion", "cancelaciones"),
        "texto": (
            "Las cancelaciones requieren al menos 24 horas de anticipación "
            "y contacto directo con el profesional."
        ),
        "fuente": "docs/corpus/cancelaciones.md",
    },
    {
        "id": "simulado-pago",
        "palabras": ("pago", "pagar"),
        "texto": "El pago se coordina directamente con el profesional.",
        "fuente": "docs/corpus/pagos.md",
    },
    {
        "id": "simulado-agendamiento",
        "palabras": ("reservar", "reserva", "agendar", "disponibilidad", "solicitud"),
        "texto": (
            "El chat permite consultar horarios y enviar una solicitud de hora. "
            "La solicitud queda pendiente hasta que el profesional la apruebe."
        ),
        "fuente": "docs/corpus/agendamiento.md",
    },
]


class AlmacenSimulado:
    """Ofrece el método que utiliza nuestro recuperador real."""

    def __init__(self):
        self.ejemplos = EJEMPLOS
        if PERFIL == "profesor":
            # Cada término localiza un documento del profesor. Así el simulador
            # devuelve las mismas fuentes que se indexan en el modo real.
            temas = {
                "clase-individual": ("clase individual",),
                "modalidad": ("modalidad", "presencial", "en linea"),
                "pagos": ("pago", "pagar"),
                "cancelaciones": ("cancel",),
                "agendamiento": ("solicitud", "agendar", "reserva"),
            }
            self.ejemplos = []
            for tema, palabras in temas.items():
                archivo = CORPUS / f"{tema}.md"
                _, _, texto = archivo.read_text(encoding="utf-8").partition("\n")
                self.ejemplos.append({
                    "id": f"simulado-{tema}",
                    "palabras": palabras,
                    "texto": texto.strip(),
                    "fuente": archivo.relative_to(RAIZ).as_posix(),
                })

    def similarity_search(self, pregunta, k=2):
        consulta = normalizar(pregunta)
        documentos = []

        # Reconocemos consultas generales sobre el catálogo.
        # Es una regla del simulador, no una búsqueda semántica.
        consulta_general = any(
            expresion in consulta
            for expresion in (
                "que servicios",
                "cuales son los servicios",
                "catalogo",
            )
        )

        for ejemplo in self.ejemplos:
            # En una consulta general seleccionamos los servicios,
            # sin incorporar automáticamente políticas.
            es_servicio = ejemplo["id"] in {
                "simulado-familiar",
                "simulado-retrato",
                "simulado-clase-individual",
            }

            coincide = any(
                palabra in consulta
                for palabra in ejemplo["palabras"]
            )

            if (consulta_general and es_servicio) or (
                not consulta_general and coincide
            ):
                documentos.append(
                    Document(
                        id=ejemplo["id"],
                        page_content=ejemplo["texto"],
                        metadata={
                            "fuente": ejemplo["fuente"],
                            "simulado": True,
                        },
                    )
                )

        # También las consultas generales respetan el límite solicitado.
        return documentos[:k]


class ModeloSimulado:
    """Devuelve el contexto numerado como un mensaje de chat."""

    def invoke(self, prompt):
        # El flujo real entrega un ChatPromptValue.
        # Leemos únicamente el mensaje del usuario, no las instrucciones.
        mensajes = prompt.to_messages()
        contenido = mensajes[-1].content
        inicio = "\n\nFragmentos recuperados:\n<contexto_recuperado>\n"
        fin = "\n</contexto_recuperado>"

        if not isinstance(contenido, str) or inicio not in contenido or not contenido.endswith(fin):
            raise ValueError("El prompt no tiene el formato esperado.")

        # Las marcas sirven para construir el prompt y quedan fuera de la respuesta.
        contexto = contenido.rsplit(inicio, 1)[1].removesuffix(fin).strip()

        # No inventamos datos, tokens ni costos del proveedor.
        # AIMessage conserva el contrato que espera registro_rag.py.
        return AIMessage(
            content=contexto if contexto else SIN_INFORMACION,
        )