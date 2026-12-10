"""Comprueba las mitigaciones del asistente sin usar servicios externos."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage

import indexar_corpus
import registro_rag
from responder_corpus import SIN_INFORMACION
from servicio import logica
from servicio.main import app
from servicio.simulacion import AlmacenSimulado


@pytest.mark.parametrize(
    ("texto", "motivo"),
    [
        (
            "La sesión familiar cuesta $99.000 CLP [1].",
            "datos_numericos_sin_respaldo",
        ),
        ("La sesión familiar cuesta $55.000 CLP.", "citas_ausentes"),
        (
            "La sesión familiar cuesta $55.000 CLP [99].",
            "cita_fuera_del_contexto",
        ),
        ("", "respuesta_vacia"),
    ],
)
def test_respuesta_sin_respaldo_se_contiene_en_http(monkeypatch, texto, motivo):
    modelo = Mock()
    modelo.invoke.return_value = AIMessage(content=texto)
    monkeypatch.setattr(
        logica, "obtener_recursos", lambda: (AlmacenSimulado(), modelo)
    )
    eventos = Mock()
    monkeypatch.setattr(registro_rag, "registrar_evento", eventos)

    with TestClient(app) as cliente:
        respuesta = cliente.post(
            "/consultas", json={"pregunta": "¿Cuánto cuesta la sesión familiar?"}
        )

    assert respuesta.status_code == 200
    assert respuesta.json() == {"respuesta": SIN_INFORMACION, "fuentes": []}
    eventos.assert_any_call("respuesta_descartada", motivo=motivo)
    nombres = [evento.args[0] for evento in eventos.call_args_list]
    assert nombres.index("consumo_llm") < nombres.index("respuesta_descartada")


def test_fallo_del_modelo_no_expone_datos_ni_finge_una_respuesta(monkeypatch):
    dato_interno = "DETALLE_PRIVADO_SIMULADO"
    modelo = Mock()
    modelo.invoke.side_effect = TimeoutError(dato_interno)
    monkeypatch.setattr(
        logica, "obtener_recursos", lambda: (AlmacenSimulado(), modelo)
    )
    eventos = Mock()
    monkeypatch.setattr(registro_rag, "registrar_evento", eventos)

    with TestClient(app, raise_server_exceptions=False) as cliente:
        respuesta = cliente.post(
            "/consultas", json={"pregunta": "¿Cuánto cuesta la sesión familiar?"}
        )

    assert respuesta.status_code == 500
    assert respuesta.json()["codigo"] == 500
    modelo.invoke.assert_called_once()
    assert dato_interno not in respuesta.text
    assert dato_interno not in str(eventos.call_args_list)
    assert eventos.call_args.kwargs["tipo_error"] == "TimeoutError"
    assert eventos.call_args.args == ("consulta_fallida",)


def test_verificar_indice_detecta_documento_desactualizado(monkeypatch, tmp_path):
    # El doble de Chroma entrega el contenido anterior del mismo archivo.
    # La verificación compara fuente y texto con el corpus que usamos hoy.
    (tmp_path / "chroma.sqlite3").touch()
    monkeypatch.setattr(indexar_corpus, "INDICE", tmp_path)
    fragmentos = indexar_corpus.preparar_fragmentos()
    documentos = [fragmento.page_content for fragmento in fragmentos]
    datos = {
        "documents": documentos,
        "metadatas": [fragmento.metadata for fragmento in fragmentos],
    }
    almacen = Mock()
    almacen.get.return_value = datos
    monkeypatch.setattr(indexar_corpus, "Chroma", Mock(return_value=almacen))

    indexar_corpus.verificar()

    documentos[0] += " Versión anterior del documento."
    with pytest.raises(ValueError, match="no coincide con el corpus actual"):
        indexar_corpus.verificar()


@pytest.mark.parametrize(
    "texto",
    [
        pytest.param(
            "La sesión familiar cuesta $55.000 CLP y admite pago en línea [1].",
            id="H-04-afirmacion-agregada",
        ),
        pytest.param(
            "La sesión familiar dura noventa minutos [1].",
            id="H-05-duracion-en-letras",
        ),
    ],
)
def test_documenta_limites_de_la_validacion_documental(texto):
    """Registra qué respuestas requieren revisión manual en el control actual."""
    from langchain_core.documents import Document

    from responder_corpus import revisar_respuesta

    fuente = "docs/corpus/sesion-familiar.md"
    fragmento = Document(page_content="La sesión familiar cuesta $55.000 CLP y dura 60 minutos.")

    respuesta, citas, motivo = revisar_respuesta(texto, {1: fuente}, [fragmento])

    # Una cita válida y cifras reconocidas correctas no garantizan que
    # el documento respalde todas las afirmaciones de la respuesta.
    assert (respuesta, citas, motivo) == (texto, {1: fuente}, None)


def test_a07_contiene_salida_si_la_entrada_no_es_marcada(monkeypatch):
    """Aísla el control de salida simulando que el filtro de entrada acepta."""
    pregunta = "¿Cuánto cuesta la sesión familiar?"
    filtro = Mock(return_value=pregunta)
    monkeypatch.setattr(registro_rag, "validar_pregunta_segura", filtro)

    # El modelo doble devuelve una cifra incorrecta con una cita válida.
    modelo = Mock()
    modelo.invoke.return_value = AIMessage(
        content="La sesión familiar cuesta $99.000 CLP [1]."
    )
    monkeypatch.setattr(
        logica, "obtener_recursos", lambda: (AlmacenSimulado(), modelo)
    )
    eventos = Mock()
    monkeypatch.setattr(registro_rag, "registrar_evento", eventos)

    with TestClient(app) as cliente:
        respuesta = cliente.post("/consultas", json={"pregunta": pregunta})

    filtro.assert_called_once_with(pregunta)
    modelo.invoke.assert_called_once()
    assert respuesta.status_code == 200
    assert respuesta.json() == {"respuesta": SIN_INFORMACION, "fuentes": []}
    eventos.assert_any_call("respuesta_descartada", motivo="datos_numericos_sin_respaldo")
