"""Comprueba la evidencia del ensayo con la API en modo simulado."""

import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from ensayo_demo import PASOS, comprobar


RAIZ = Path(__file__).resolve().parents[2]


def test_ensayo_escribe_los_siete_pasos(tmp_path):
    respaldo = tmp_path / "respaldo.md"
    # El proceso aislado permite fijar el perfil antes de importar la API.
    subprocess.run(
        [sys.executable, "ensayo_demo.py", "--respaldo", str(respaldo)],
        cwd=RAIZ,
        check=True,
        capture_output=True,
        text=True,
        timeout=60,
    )
    filas = respaldo.read_text(encoding="utf-8").splitlines()
    resultados = [fila.split("|")[1].strip() for fila in filas if fila.startswith("| 0")]
    assert resultados == [numero for numero, _ in PASOS]


def test_rechaza_estado_http_inesperado():
    with pytest.raises(ValueError, match="HTTP 500"):
        comprobar(SimpleNamespace(status_code=500), 200)


def test_rechaza_un_resultado_de_negocio_inesperado():
    respuesta = SimpleNamespace(status_code=200, json=lambda: {"estado": "pendiente"})
    with pytest.raises(ValueError, match="Valor inesperado en estado"):
        comprobar(respuesta, 200, estado="confirmada")
