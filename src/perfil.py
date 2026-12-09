"""Rutas del perfil profesional seleccionado al iniciar la aplicación."""

import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / ".env")
PERFIL = os.getenv("PERFIL_PROFESIONAL", "fotografia").strip().lower()

# Conservamos las rutas originales de fotografía para reabrir su índice y
# mantener válidas las citas de las entregas anteriores.
if PERFIL == "fotografia":
    CATALOGO = RAIZ / "src" / "datos_profesional.json"
    CORPUS = RAIZ / "docs" / "corpus"
    INDICE = RAIZ / "vectorstore"
elif PERFIL == "profesor":
    CATALOGO = RAIZ / "src" / "datos_profesor.json"
    CORPUS = RAIZ / "docs" / "corpus" / "profesor"
    INDICE = RAIZ / "vectorstore" / "profesor"
else:
    raise ValueError("PERFIL_PROFESIONAL debe ser fotografia o profesor.")
