"""Pruebas de selección del modo, sin recursos externos."""

from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app
from servicio.simulacion import AlmacenSimulado, ModeloSimulado


@pytest.fixture
def recursos_limpios(monkeypatch):
    """Aísla la caché y evita escribir logs durante estas pruebas."""
    monkeypatch.setattr(logica, "_recursos", None)
    monkeypatch.setattr(logica, "_modo_recursos", None)
    monkeypatch.setattr(logica, "configurar_logger", Mock())


def test_modo_predeterminado_es_real(monkeypatch):
    monkeypatch.delenv("RAG_MODO", raising=False)

    assert logica.modo_rag() == "real"


def test_rechaza_modo_desconocido(monkeypatch):
    monkeypatch.setenv("RAG_MODO", "modo-inexistente")

    with pytest.raises(RuntimeError, match="RAG_MODO"):
        logica.modo_rag()


def test_simulacion_no_prepara_recursos_reales(
    monkeypatch,
    recursos_limpios,
):
    monkeypatch.setenv("RAG_MODO", "simulado")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    # Cualquier intento de preparar recursos reales hará fallar la prueba.
    prohibido = Mock(
        side_effect=AssertionError("No deben prepararse recursos reales.")
    )
    monkeypatch.setattr(logica, "load_dotenv", prohibido)
    monkeypatch.setattr(logica, "abrir_indice", prohibido)
    monkeypatch.setattr(logica, "ChatGoogleGenerativeAI", prohibido)

    almacen, modelo = logica.obtener_recursos()

    assert isinstance(almacen, AlmacenSimulado)
    assert isinstance(modelo, ModeloSimulado)
    prohibido.assert_not_called()


def test_modo_real_sin_clave_falla_sin_activar_simulacion(
    monkeypatch,
    recursos_limpios,
):
    monkeypatch.setenv("RAG_MODO", "real")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    # Evitamos que un archivo .env local aporte una clave durante la prueba.
    monkeypatch.setattr(logica, "load_dotenv", Mock())

    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        logica.obtener_recursos()

    assert logica._recursos is None


def test_salud_informa_simulacion_sin_inicializar_recursos(monkeypatch):
    monkeypatch.setenv("RAG_MODO", "simulado")

    preparar = Mock(
        side_effect=AssertionError("Salud no debe preparar recursos.")
    )
    monkeypatch.setattr(logica, "obtener_recursos", preparar)

    with TestClient(app) as cliente:
        respuesta = cliente.get("/salud")

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "estado": "ok",
        "modo_rag": "simulado",
    }
    preparar.assert_not_called()

def test_seguimiento_documental_por_sesion(monkeypatch, recursos_limpios):
    """Cada cliente recupera la duración del servicio de su conversación."""
    from collections import OrderedDict

    monkeypatch.setenv("RAG_MODO", "simulado")
    monkeypatch.setattr(logica, "_servicios_por_sesion", OrderedDict())

    with TestClient(app) as cliente:
        def consultar(sesion, pregunta):
            respuesta = cliente.post(
                "/consultas", json={"session_id": sesion, "pregunta": pregunta},
            )
            assert respuesta.status_code == 200
            return respuesta.json()

        # Intercalamos los turnos para detectar si comparten un referente global.
        consultar("cliente-a", "¿Cuánto cuesta el retrato profesional?")
        consultar("cliente-b", "¿Cuánto cuesta la sesión familiar?")
        for sesion, minutos, fuente in (
            ("cliente-a", "45 minutos", "retrato-profesional.md"),
            ("cliente-b", "60 minutos", "sesion-familiar.md"),
        ):
            resultado = consultar(sesion, "¿Y cuánto dura ese servicio?")
            assert minutos in resultado["respuesta"]
            assert resultado["fuentes"] == [f"docs/corpus/{fuente}"]

        nuevo = consultar("cliente-c", "¿Y cuánto dura?")
        assert nuevo == {"respuesta": "¿Por cuál servicio estás consultando?", "fuentes": []}

        consultar("cliente-a", "Compara el retrato profesional y la sesión familiar")
        assert consultar("cliente-a", "¿Y cuánto dura?") == nuevo


def test_seguimiento_pierde_contexto_tras_reinicio(
    monkeypatch,
    recursos_limpios,
):
    """Fija el límite documentado: el contexto vive en memoria del proceso."""
    from collections import OrderedDict
    from pathlib import Path

    from src import consumir_gemini, perfil
    from servicio import simulacion

    monkeypatch.setenv("RAG_MODO", "simulado")
    raiz = Path(__file__).resolve().parents[1]
    corpus_profesor = raiz / "docs" / "corpus" / "profesor"
    catalogo_profesor = raiz / "src" / "datos_profesor.json"

    # Los módulos cargan estas rutas al importarse; fijamos el perfil de esta
    # prueba explícitamente para que no dependa del .env de cada computador.
    monkeypatch.setattr(perfil, "PERFIL", "profesor")
    monkeypatch.setattr(perfil, "CORPUS", corpus_profesor)
    monkeypatch.setattr(perfil, "CATALOGO", catalogo_profesor)
    monkeypatch.setattr(consumir_gemini, "CATALOGO", catalogo_profesor)
    monkeypatch.setattr(simulacion, "PERFIL", "profesor")
    monkeypatch.setattr(simulacion, "CORPUS", corpus_profesor)
    monkeypatch.setattr(logica, "_servicios_por_sesion", OrderedDict())

    with TestClient(app) as cliente:
        pregunta_inicial = cliente.post(
            "/consultas",
            json={
                "session_id": "sesion-reinicio",
                "pregunta": "¿Cuánto cuesta la clase individual?",
            },
        )
        assert pregunta_inicial.status_code == 200
        assert any(
            servicio.lower() == "clase individual"
            for servicio in logica._servicios_por_sesion.values()
        )

        # El diccionario vacío representa el estado de una API recién iniciada.
        logica._servicios_por_sesion.clear()

        seguimiento = cliente.post(
            "/consultas",
            json={
                "session_id": "sesion-reinicio",
                "pregunta": "¿Y cuánto dura?",
            },
        )

    assert seguimiento.status_code == 200
    assert seguimiento.json() == {
        "respuesta": "¿Por cuál servicio estás consultando?",
        "fuentes": [],
    }
