"""Comprueba los componentes de prueba sin llamadas externas."""

from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate

from responder_corpus import SIN_INFORMACION
from servicio.simulacion import AlmacenSimulado, ModeloSimulado


def test_almacen_reconoce_consulta_con_mayusculas_y_tildes():
    """La normalización permite mantener escenarios equivalentes."""
    documentos = AlmacenSimulado().similarity_search(
        "¿CUÁNTO CUESTA LA SESIÓN FAMILIAR?"
    )

    assert len(documentos) == 1
    assert documentos[0].metadata["fuente"] == (
        "docs/corpus/sesion-familiar.md"
    )


def test_almacen_respeta_k():
    """Una consulta compuesta no puede superar el límite solicitado."""
    documentos = AlmacenSimulado().similarity_search(
        "Compara el retrato y la sesión familiar",
        k=1,
    )

    assert len(documentos) == 1


def test_almacen_no_inventa_documentos_para_direccion():
    """Una pregunta sin datos disponibles produce una lista vacía."""
    documentos = AlmacenSimulado().similarity_search(
        "¿Cuál es la dirección exacta del estudio?"
    )

    assert documentos == []


def test_modelo_conserva_contexto_y_abstencion():
    """El modelo simulado no redacta información adicional."""
    plantilla = ChatPromptTemplate.from_messages([
        ("system", "Instrucciones de prueba."),
        (
            "human",
            "Pregunta:\n{pregunta}\n\nFragmentos recuperados:\n<contexto_recuperado>\n{contexto}\n</contexto_recuperado>",
        ),
    ])

    for contexto, esperado in [
        ("[1] Información controlada.", "[1] Información controlada."),
        ("", SIN_INFORMACION),
    ]:
        prompt = plantilla.invoke({
            "pregunta": "Consulta de prueba",
            "contexto": contexto,
        })

        mensaje = ModeloSimulado().invoke(prompt)

        assert mensaje.content == esperado
        assert mensaje.usage_metadata is None


def test_contrato_simulacion_utiliza_documentos_y_mensajes():
    """Comprueba los tipos que consumen los componentes reales."""
    almacen = AlmacenSimulado()

    for pregunta in ("Sesión familiar", "Dirección exacta"):
        documentos = almacen.similarity_search(pregunta)

        assert isinstance(documentos, list)
        assert all(isinstance(doc, Document) for doc in documentos)

    plantilla = ChatPromptTemplate.from_messages([
        ("human", "Pregunta:\nPrueba\n\nFragmentos recuperados:\n<contexto_recuperado>\n[1] Dato.\n</contexto_recuperado>"),
    ])

    mensaje = ModeloSimulado().invoke(plantilla.invoke({}))

    assert isinstance(mensaje, AIMessage)
    assert isinstance(mensaje.content, str)

def test_consulta_general_recupera_los_dos_servicios():
    """Una consulta general no exige conocer los nombres del catálogo."""
    documentos = AlmacenSimulado().similarity_search(
        "¿Qué servicios ofrece el profesional?",
        k=2,
    )

    # El catálogo de prueba tiene exactamente estos dos servicios.
    # Las políticas no deben sustituirlos en esta consulta.
    assert [doc.metadata["fuente"] for doc in documentos] == [
        "docs/corpus/sesion-familiar.md",
        "docs/corpus/retrato-profesional.md",
    ]