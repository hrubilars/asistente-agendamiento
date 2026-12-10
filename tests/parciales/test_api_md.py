"""Comprueba los auxiliares que preparan la referencia de API."""

from generar_api_md import comprobar, json_bloque


class RespuestaSimulada:
    """Representa la parte de una respuesta HTTP que usa el generador."""

    def __init__(self, estado, cuerpo):
        self.status_code = estado
        self._cuerpo = cuerpo

    def json(self):
        return self._cuerpo


def test_comprobar_devuelve_respuesta_con_campos_esperados():
    respuesta = RespuestaSimulada(200, {"estado": "ok"})

    assert comprobar(respuesta, 200, {"estado": "ok"}) == {"estado": "ok"}


def test_comprobar_falla_si_el_estado_http_no_coincide():
    respuesta = RespuestaSimulada(500, {"mensaje": "error"})

    try:
        comprobar(respuesta, 200)
    except RuntimeError as error:
        assert "HTTP 500" in str(error)
    else:
        raise AssertionError("Debió rechazar un estado HTTP inesperado.")


def test_comprobar_falla_si_un_campo_no_coincide():
    respuesta = RespuestaSimulada(200, {"estado": "pendiente"})

    try:
        comprobar(respuesta, 200, {"estado": "confirmada"})
    except RuntimeError as error:
        assert "estado" in str(error)
    else:
        raise AssertionError("Debió rechazar el campo inesperado.")


def test_json_bloque_conserva_tildes_y_formatea():
    assert json_bloque({"respuesta": "Está lista"}) == (
        '{\n  "respuesta": "Está lista"\n}'
    )
