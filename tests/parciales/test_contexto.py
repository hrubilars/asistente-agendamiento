"""Pruebas aisladas del contexto numerado que recibe el modelo."""

import pytest
from langchain_core.documents import Document

from recuperar_corpus import formatear_contexto


def test_numera_fragmentos_y_conserva_sus_fuentes():
    """Cada fragmento debe quedar asociado al número correcto."""
    # Creamos documentos locales: no abrimos Chroma ni usamos Gemini.
    documentos = [
        Document(
            page_content="El servicio A dura 45 minutos.",
            metadata={"fuente": "servicio-a.md"},
        ),
        Document(
            page_content="Las cancelaciones requieren aviso previo.",
            metadata={"fuente": "cancelaciones.md"},
        ),
    ]

    contexto, citas = formatear_contexto(documentos)

    # Comprobamos el comportamiento concreto de la numeración.
    assert contexto == (
        "[1] El servicio A dura 45 minutos.\n\n"
        "[2] Las cancelaciones requieren aviso previo."
    )
    assert citas == {
        1: "servicio-a.md",
        2: "cancelaciones.md",
    }


def test_sin_documentos_devuelve_contexto_y_mapa_vacios():
    """La ausencia de documentos tiene una salida definida."""
    contexto, citas = formatear_contexto([])

    assert contexto == ""
    assert citas == {}


@pytest.mark.parametrize("metadata", [{}, {"fuente": ""}])
def test_rechaza_fragmentos_sin_fuente_utilizable(metadata):
    """No debemos preparar una cita cuyo origen se desconoce."""
    documento = Document(
        page_content="Información de ejemplo.",
        metadata=metadata,
    )

    with pytest.raises(ValueError, match="no tiene fuente"):
        formatear_contexto([documento])


def test_contrato_devuelve_texto_y_mapa_numerado():
    """Comprueba la forma de salida, incluida la variante vacía."""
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
        resultado = formatear_contexto(documentos)

        # El siguiente componente espera una pareja de dos elementos.
        assert isinstance(resultado, tuple)
        assert len(resultado) == 2

        contexto, citas = resultado

        assert isinstance(contexto, str)
        assert isinstance(citas, dict)
        assert len(citas) == len(documentos)

        # Las referencias son enteros consecutivos desde uno.
        assert list(citas) == list(range(1, len(documentos) + 1))
        assert all(isinstance(fuente, str) for fuente in citas.values())