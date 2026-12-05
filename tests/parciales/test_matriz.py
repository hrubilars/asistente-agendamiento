"""Pruebas aisladas del comparador y de la huella de la matriz."""

from types import SimpleNamespace

from ejecutar_matriz import huella, motivos_de_falla


def respuesta_de_prueba(estado, texto, datos=None):
    """Construye una respuesta con los campos que usa el comparador."""
    # Estas respuestas se crean en memoria. Así podemos provocar un
    # resultado concreto sin arrancar FastAPI ni consultar un modelo.
    return SimpleNamespace(
        status_code=estado,
        text=texto,
        json=lambda: datos,
    )


def test_acepta_estado_y_contenido_correctos():
    """Una respuesta que cumple todas las condiciones no genera motivos."""
    esperado = {"estado": 200, "contiene": ["35.000"]}
    respuesta = respuesta_de_prueba(200, "El retrato cuesta $35.000 CLP.")

    assert motivos_de_falla(esperado, respuesta) == []


def test_detecta_estado_http_distinto():
    """El texto correcto no da por aprobado un estado HTTP equivocado."""
    esperado = {"estado": 422, "contiene": ["body.pregunta"]}
    respuesta = respuesta_de_prueba(200, "body.pregunta")

    assert motivos_de_falla(esperado, respuesta) == [
        "HTTP 200; se esperaba 422",
    ]


def test_detecta_fragmentos_que_faltan_y_que_sobran():
    """Informa las dos diferencias aunque ocurran en la misma respuesta."""
    esperado = {
        "estado": 200,
        "contiene": ["35.000"],
        "no_contiene": ["Reserva confirmada"],
    }
    respuesta = respuesta_de_prueba(200, "Reserva confirmada")

    assert motivos_de_falla(esperado, respuesta) == [
        "Falta el fragmento esperado: '35.000'.",
        "Apareció un fragmento inesperado: 'Reserva confirmada'.",
    ]


def test_detecta_una_fuente_en_una_abstencion():
    """Una abstención debe devolver explícitamente una lista vacía."""
    esperado = {"estado": 200, "fuentes": []}
    fuente = "docs/corpus/retrato-profesional.md"
    respuesta = respuesta_de_prueba(
        200,
        "No tengo información suficiente.",
        {"fuentes": [fuente]},
    )

    assert motivos_de_falla(esperado, respuesta) == [
        f"Fuentes recibidas: {[fuente]!r}. Fuentes esperadas: [].",
    ]


def test_contrato_los_motivos_son_una_lista_de_textos():
    """La salida tiene el mismo tipo cuando el caso pasa y cuando falla."""
    esperado = {"estado": 200, "contiene": ["35.000"]}
    respuestas = (
        respuesta_de_prueba(200, "El retrato cuesta $35.000 CLP."),
        respuesta_de_prueba(500, "Error interno"),
    )

    # La consola y el registro consumen esta misma lista.
    for respuesta in respuestas:
        motivos = motivos_de_falla(esperado, respuesta)
        assert isinstance(motivos, list)
        assert all(isinstance(motivo, str) for motivo in motivos)


def test_la_huella_cambia_si_cambia_un_escenario():
    """Cambiar lo esperado debe dejar obsoleto el registro anterior."""
    original = [{"id": "MP-01", "esperado": {"estado": 200}}]
    modificada = [{"id": "MP-01", "esperado": {"estado": 422}}]

    assert huella(original) == huella(list(original))
    assert huella(original) != huella(modificada)