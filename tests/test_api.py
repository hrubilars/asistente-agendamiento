"""Pruebas de la API con respuestas simuladas, sin consumir tokens."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app


@pytest.fixture
def cliente(monkeypatch):
    """Prepara un cliente que prueba la API sin levantar Uvicorn."""
    # Si alguna prueba intenta inicializar el RAG real, debe fallar.
    # Así evitamos llamadas accidentales al proveedor.
    monkeypatch.setattr(
        logica,
        "obtener_recursos",
        Mock(
            side_effect=AssertionError(
                "Estas pruebas no deben inicializar el RAG real."
            )
        ),
    )

    with TestClient(app) as cliente_pruebas:
        yield cliente_pruebas


def test_salud_responde_sin_consultar_rag(cliente, monkeypatch):
    """La comprobación de salud no depende del modelo."""
    responder = Mock()
    monkeypatch.setattr(logica, "responder", responder)

    respuesta = cliente.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"estado": "ok"}
    responder.assert_not_called()


@pytest.mark.parametrize("ruta", ["/docs", "/openapi.json"])
def test_documentacion_disponible(cliente, monkeypatch, ruta):
    """La documentación se abre sin ejecutar consultas."""
    responder = Mock()
    monkeypatch.setattr(logica, "responder", responder)

    respuesta = cliente.get(ruta)

    assert respuesta.status_code == 200
    responder.assert_not_called()

    # El esquema OpenAPI debe describir nuestras dos rutas.
    if ruta == "/openapi.json":
        rutas = respuesta.json()["paths"]
        assert "get" in rutas["/salud"]
        assert "post" in rutas["/consultas"]


def test_consulta_devuelve_respuesta_y_fuentes(cliente, monkeypatch):
    """La API entrega el resultado de la lógica con el contrato acordado."""
    pregunta = "¿Cuánto cuesta la sesión familiar?"
    texto = "La sesión familiar cuesta $55.000 CLP [1]."
    fuentes = ["docs/corpus/sesion-familiar.md"]

    # Sustituimos la lógica por un resultado controlado.
    # Probamos la capa HTTP; el RAG tiene sus propias pruebas.
    responder = Mock(return_value=(texto, fuentes))
    monkeypatch.setattr(logica, "responder", responder)

    respuesta = cliente.post(
        "/consultas",
        json={"pregunta": pregunta},
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "respuesta": texto,
        "fuentes": fuentes,
    }
    responder.assert_called_once_with(pregunta)


def test_consulta_conserva_abstencion(cliente, monkeypatch):
    """Una abstención mantiene el formato y las fuentes vacías."""
    texto = (
        "No tengo información suficiente en los documentos para responder."
    )
    responder = Mock(return_value=(texto, []))
    monkeypatch.setattr(logica, "responder", responder)

    respuesta = cliente.post(
        "/consultas",
        json={"pregunta": "¿Cuál es la dirección exacta?"},
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "respuesta": texto,
        "fuentes": [],
    }