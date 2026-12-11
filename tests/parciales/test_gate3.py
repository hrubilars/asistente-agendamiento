"""Comprueba el cálculo técnico y la visibilidad de los controles humanos."""

import pytest

from verificar_gate3 import CRITERIOS, FALLA, NO_APLICA, PASA, PENDIENTE, construir_informe


@pytest.fixture
def evidencias():
    """Aísla el cálculo del informe de Docker y de los servicios externos."""
    resultados = {
        fuente: PASA for criterio in CRITERIOS for fuente in criterio["fuentes"]
    }
    resultados["transferencia"] = NO_APLICA
    return resultados


def test_exencion_no_resta_puntos_y_los_controles_humanos_siguen_visibles(evidencias):
    informe, puntos, condiciones = construir_informe(evidencias)
    assert puntos == 100
    assert "readme: PASA, transferencia: NO APLICA | 5.00" in informe
    assert condiciones == [PASA, PASA, PENDIENTE, PENDIENTE]
    assert "NC-3 · PENDIENTE" in informe
    assert "NC-4 · PENDIENTE" in informe


def test_exencion_no_compensa_un_readme_fallido(evidencias):
    evidencias["readme"] = FALLA
    informe, puntos, _ = construir_informe(evidencias)
    assert puntos == 95
    assert "readme: FALLA, transferencia: NO APLICA | 0.00" in informe


def test_fallo_de_docker_conserva_la_condicion_tecnica_fallida(evidencias):
    evidencias["stack"] = FALLA
    informe, puntos, condiciones = construir_informe(evidencias)
    assert puntos == 93.75
    assert condiciones[0] == FALLA
    assert "NC-1 · FALLA" in informe
