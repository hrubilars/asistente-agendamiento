"""Verifica el registro de consumo sin llamadas a Gemini."""

from unittest.mock import Mock

import pytest
from langchain_core.documents import Document
from langchain_core.messages import AIMessage

import registro_rag as rag
from responder_corpus import SIN_INFORMACION


@pytest.mark.parametrize(
    "respuesta, motivo_descarte",
    [
        ("La sesión familiar cuesta $55.000 CLP [99].", "cita_fuera_del_contexto"),
        ("", "respuesta_vacia"),
        ("La sesión familiar cuesta $55.000 CLP.", "citas_ausentes"),
        ("La sesión familiar cuesta $55.000 CLP [1].", None),
    ],
)
def test_registra_consumo_antes_de_validar(
    monkeypatch, respuesta, motivo_descarte
):
    """Cada generación registra consumo, incluso si se rechaza el texto."""
    documento = Document(
        page_content="La sesión familiar cuesta $55.000 CLP.",
        metadata={"fuente": "docs/corpus/sesion-familiar.md"},
    )

    # Simulamos recuperación y construcción del prompt.
    # No abrimos Chroma ni solicitamos embeddings.
    monkeypatch.setattr(
        rag,
        "recuperar_fragmentos",
        Mock(return_value=[documento]),
    )
    monkeypatch.setattr(
        rag,
        "formatear_contexto",
        Mock(
            return_value=(
                "[1] La sesión familiar cuesta $55.000 CLP.",
                {1: "docs/corpus/sesion-familiar.md"},
            )
        ),
    )
    plantilla = Mock()
    plantilla.invoke.return_value = "Prompt simulado"
    monkeypatch.setattr(rag, "construir_prompt", Mock(return_value=plantilla))

    # El modelo simulado devuelve contenido y consumo como lo haría
    # una respuesta real, pero sin conectarse al proveedor.
    modelo = Mock()
    modelo.invoke.return_value = AIMessage(
        content=respuesta,
        usage_metadata={
            "input_tokens": 100,
            "output_tokens": 20,
            "total_tokens": 120,
        },
    )

    # Usamos tarifas de prueba conocidas para comprobar el cálculo.
    monkeypatch.setattr(
        rag,
        "TARIFAS_MODELOS",
        {
            "modelo-prueba": {
                "entrada": 0.000001,
                "salida": 0.000002,
            }
        },
    )

    # Capturamos los eventos en memoria: no escribimos archivos de logs.
    eventos = []

    def capturar_evento(evento, **datos):
        eventos.append((evento, datos))

    monkeypatch.setattr(rag, "registrar_evento", capturar_evento)

    registro = rag.registrar_consulta(
        object(),
        modelo,
        "¿Cuánto cuesta la sesión familiar?",
        nombre_modelo="modelo-prueba",
    )
    assert registro["tokens"]["total_tokens"] == 120

    # Cada generación debe producir exactamente un evento de consumo.
    consumos = [
        datos for evento, datos in eventos if evento == "consumo_llm"
    ]
    assert len(consumos) == 1
    assert consumos[0]["input_tokens"] == 100
    assert consumos[0]["output_tokens"] == 20
    assert consumos[0]["total_tokens"] == 120
    assert consumos[0]["costo_generacion_estimado_usd"] == pytest.approx(
        0.000140
    )
    modelo.invoke.assert_called_once()

    nombres = [evento for evento, _ in eventos]

    assert "consulta_fallida" not in nombres
    if motivo_descarte:
        assert registro["respuesta"] == SIN_INFORMACION
        assert registro["fuentes_citadas"] == {}
        assert ("respuesta_descartada", {"motivo": motivo_descarte}) in eventos
        assert nombres.index("consumo_llm") < nombres.index("respuesta_descartada")
        assert nombres.index("respuesta_descartada") < nombres.index("consulta_finalizada")
    else:
        assert registro["respuesta"] == respuesta
        assert nombres.index("consumo_llm") < nombres.index("consulta_finalizada")

@pytest.mark.parametrize(
    "modelo, activado, es_pregunta_del_guion, espera_registro",
    [
        ("gemini-prueba", "1", True, True),
        ("simulado", "1", True, True),
        ("gemini-prueba", "1", False, False),
        ("gemini-prueba", "0", True, False),
    ],
)
def test_resumen_demo_respeta_la_lista_y_la_activacion(
    monkeypatch, tmp_path, modelo, activado, es_pregunta_del_guion, espera_registro
):
    """El resumen de demo admite ambos modos y limita las preguntas guardadas."""
    import json

    monkeypatch.setattr(rag, "RAIZ", tmp_path)
    monkeypatch.setenv("REGISTRO_DEMO", activado)
    pregunta = (
        "¿Cuánto cuesta la sesión familiar?"
        if es_pregunta_del_guion
        else "Consulta libre de prueba"
    )
    registro = {
        "timestamp": "2026-12-14T13:00:00+00:00",
        "trace_id": "demo-prueba",
        "modelo_solicitado": modelo,
        "abstencion": False,
    }
    metricas = {
        "tiempos_ms": {"generacion": 10},
        "input_tokens": 100,
        "output_tokens": 20,
        "costo_generacion_estimado_usd": 0.001,
    }
    rag.registrar_resumen_demo(pregunta, registro, metricas)

    archivo = tmp_path / "logs" / "consultas_demo.jsonl"
    assert archivo.is_file() == espera_registro
    if espera_registro:
        linea = json.loads(archivo.read_text(encoding="utf-8"))
        assert linea["pregunta"] == pregunta
        assert linea["modelo"] == modelo
        assert linea["trace_id"] == registro["trace_id"]
        assert linea["timestamp"] == registro["timestamp"]
        assert {campo: linea[campo] for campo in metricas} == metricas
