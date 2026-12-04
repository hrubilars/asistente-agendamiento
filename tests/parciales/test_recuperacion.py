"""Pruebas del componente que solicita documentos al almacén."""

from unittest.mock import Mock

from langchain_core.documents import Document

from recuperar_corpus import recuperar_fragmentos


def test_transmite_pregunta_y_k_al_almacen():
    """El recuperador debe respetar los parámetros solicitados."""
    documentos = [
        Document(
            page_content="Información de ejemplo.",
            metadata={"fuente": "servicio.md"},
        ),
    ]

    # Sustituimos Chroma, pero ejecutamos recuperar_fragmentos de verdad.
    almacen = Mock()
    almacen.similarity_search.return_value = documentos

    resultado = recuperar_fragmentos(
        almacen,
        "¿Cuánto dura el servicio?",
        k=3,
    )

    almacen.similarity_search.assert_called_once_with(
        "¿Cuánto dura el servicio?",
        k=3,
    )
    assert resultado == documentos


def test_utiliza_dos_fragmentos_por_defecto():
    """Sin indicar k, se conserva el valor predeterminado."""
    almacen = Mock()
    almacen.similarity_search.return_value = []

    recuperar_fragmentos(almacen, "Consulta de ejemplo")

    almacen.similarity_search.assert_called_once_with(
        "Consulta de ejemplo",
        k=2,
    )


def test_conserva_resultado_vacio():
    """Si el almacén no encuentra documentos, no los inventamos."""
    almacen = Mock()
    almacen.similarity_search.return_value = []

    assert recuperar_fragmentos(almacen, "Pregunta sin evidencia") == []


def test_contrato_devuelve_lista_de_documentos():
    """El siguiente componente espera documentos, incluso si son cero."""
    casos = [
        [],
        [
            Document(
                page_content="Contenido de prueba.",
                metadata={"fuente": "documento.md"},
            ),
        ],
    ]

    for documentos in casos:
        almacen = Mock()
        almacen.similarity_search.return_value = documentos

        resultado = recuperar_fragmentos(almacen, "Consulta de prueba")

        assert isinstance(resultado, list)
        assert all(isinstance(doc, Document) for doc in resultado)
        assert all(isinstance(doc.page_content, str) for doc in resultado)
        assert all(isinstance(doc.metadata, dict) for doc in resultado)