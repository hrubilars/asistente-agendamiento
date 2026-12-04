"""Pruebas de validación de referencias documentales."""

import pytest

from responder_corpus import SIN_INFORMACION, validar_citas


def test_conserva_solo_fuentes_citadas_sin_repetir():
    """Repetir [1] no debe duplicar esa referencia en el resultado."""
    mapa = {
        1: "servicio.md",
        2: "cancelaciones.md",
    }

    resultado = validar_citas(
        "Primera afirmación [1]. Segunda afirmación [1].",
        mapa,
    )

    assert resultado == {1: "servicio.md"}


def test_abstencion_no_devuelve_fuentes():
    """La frase de abstención tiene una salida definida."""
    resultado = validar_citas(
        SIN_INFORMACION,
        {1: "documento.md"},
    )

    assert resultado == {}


@pytest.mark.parametrize("numero", [0, 99])
def test_rechaza_referencias_inexistentes(numero):
    """El modelo no puede citar números ausentes del contexto."""
    with pytest.raises(ValueError, match="no se recuperó"):
        validar_citas(
            f"Información de ejemplo [{numero}].",
            {1: "documento.md"},
        )


def test_rechaza_respuesta_informativa_sin_citas():
    """Una respuesta normal debe indicar sus referencias."""
    with pytest.raises(ValueError, match="sin citas"):
        validar_citas(
            "Información sin referencia documental.",
            {1: "documento.md"},
        )


def test_contrato_devuelve_diccionario_de_numeros_y_fuentes():
    """Incluye tanto una respuesta citada como la abstención."""
    casos = [
        ("Información [1].", {1: "documento.md"}),
        (SIN_INFORMACION, {}),
    ]

    for texto, mapa in casos:
        resultado = validar_citas(texto, mapa)

        assert isinstance(resultado, dict)
        assert all(type(numero) is int for numero in resultado)
        assert all(isinstance(fuente, str) for fuente in resultado.values())
        assert set(resultado).issubset(mapa)