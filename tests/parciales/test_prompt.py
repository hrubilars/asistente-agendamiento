"""Pruebas del prompt, sin invocar ningún modelo."""

import pytest
from langchain_core.messages import HumanMessage, SystemMessage

import responder_corpus


@pytest.fixture
def prompt_base(monkeypatch):
    """Desactiva la selección local únicamente durante cada prueba."""
    # No leemos .local/prompt_activo.json.
    # Al terminar, pytest restaura la función original.
    monkeypatch.setattr(
        responder_corpus,
        "cargar_version_activa",
        lambda: None,
    )
    return responder_corpus.construir_prompt()


def test_incluye_pregunta_y_contexto(prompt_base):
    """La información variable debe llegar al mensaje del usuario."""
    mensajes = prompt_base.invoke({
        "pregunta": "CONSULTA_DE_PRUEBA",
        "contexto": "[1] CONTEXTO_DE_PRUEBA",
    }).to_messages()

    assert "CONSULTA_DE_PRUEBA" in mensajes[1].content
    assert "[1] CONTEXTO_DE_PRUEBA" in mensajes[1].content


def test_separa_instrucciones_de_datos(prompt_base):
    """La pregunta y el documento no se convierten en reglas del sistema."""
    mensajes = prompt_base.invoke({
        "pregunta": "MARCADOR_PREGUNTA",
        "contexto": "MARCADOR_DOCUMENTO",
    }).to_messages()

    sistema = mensajes[0].content

    assert "MARCADOR_PREGUNTA" not in sistema
    assert "MARCADOR_DOCUMENTO" not in sistema

    # El prompt base debe establecer cómo reconocer la abstención.
    assert responder_corpus.SIN_INFORMACION in sistema


def test_utiliza_prompt_aprobado_como_texto_literal(monkeypatch):
    """Las llaves del texto aprobado no crean variables nuevas."""
    texto_aprobado = "Regla aprobada con ejemplo literal: {campo}."

    monkeypatch.setattr(
        responder_corpus,
        "cargar_version_activa",
        lambda: {"texto": texto_aprobado},
    )

    plantilla = responder_corpus.construir_prompt()
    mensajes = plantilla.invoke({
        "pregunta": "Pregunta de prueba",
        "contexto": "[1] Documento de prueba",
    }).to_messages()

    assert mensajes[0].content == texto_aprobado
    assert "Pregunta de prueba" in mensajes[1].content


def test_contrato_produce_mensajes_de_sistema_y_usuario(prompt_base):
    """Comprueba los tipos que recibirá el modelo de chat."""
    for contexto in ("", "[1] Contenido de ejemplo"):
        mensajes = prompt_base.invoke({
            "pregunta": "Pregunta de prueba",
            "contexto": contexto,
        }).to_messages()

        assert len(mensajes) == 2
        assert isinstance(mensajes[0], SystemMessage)
        assert isinstance(mensajes[1], HumanMessage)
        assert all(isinstance(mensaje.content, str) for mensaje in mensajes)