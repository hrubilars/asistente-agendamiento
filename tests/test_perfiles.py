"""Comprueba la configuración que reciben la API y el indexador al arrancar."""

import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize(
    ("perfil", "pregunta", "duracion", "fuente"),
    [
        ("fotografia", "¿Cuánto dura el retrato profesional?", "45 minutos",
         "docs/corpus/retrato-profesional.md"),
        ("profesor", "¿Cuánto dura la clase individual?", "60 minutos",
         "docs/corpus/profesor/clase-individual.md"),
    ],
)
def test_consulta_usa_los_documentos_del_perfil(perfil, pregunta, duracion, fuente):
    # Un proceso nuevo reproduce el cambio de configuración de un contenedor.
    # Comprobamos tanto el material que se indexaría como la respuesta HTTP.
    programa = """
import sys
from fastapi.testclient import TestClient
from servicio.main import app
from indexar_corpus import COLECCION, preparar_fragmentos
from src.consumir_gemini import cargar_datos_profesional

perfil, pregunta, duracion, fuente = sys.argv[1:]
assert COLECCION == perfil
assert fuente in {d.metadata["fuente"] for d in preparar_fragmentos()}
servicio = cargar_datos_profesional()["servicios"][0]
assert servicio["nombre"].lower() in pregunta.lower()
with TestClient(app) as cliente:
    respuesta = cliente.post("/consultas", json={"pregunta": pregunta})
    assert respuesta.status_code == 200, respuesta.text
    assert duracion in respuesta.json()["respuesta"]
    assert respuesta.json()["fuentes"] == [fuente]
"""
    entorno = dict(os.environ, PERFIL_PROFESIONAL=perfil, RAG_MODO="simulado")
    subprocess.run(
        [sys.executable, "-c", programa, perfil, pregunta, duracion, fuente],
        env=entorno, check=True,
    )
