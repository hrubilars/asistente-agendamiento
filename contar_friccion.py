"""Cuenta las observaciones del diario y comprueba su cobertura en el README."""

import argparse
import re
import unicodedata
from collections import Counter
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def normal(texto):
    """Compara títulos sin distinguir mayúsculas, tildes ni espacios repetidos."""
    caracteres = unicodedata.normalize("NFD", texto.casefold())
    sin_tildes = "".join(letra for letra in caracteres if not unicodedata.combining(letra))
    return " ".join(sin_tildes.split())


def secciones(texto):
    """Agrupa el contenido por encabezado e ignora encabezados dentro de código."""
    resultado = {}
    actual = None
    en_codigo = False
    for linea in texto.splitlines():
        if linea.lstrip().startswith("```"):
            en_codigo = not en_codigo
        titulo = None if en_codigo else re.match(r"^#{1,6}\s+(.+?)\s*$", linea)
        if titulo:
            actual = normal(titulo[1])
            resultado.setdefault(actual, [])
        elif actual:
            resultado[actual].append(linea)
    return {titulo: "\n".join(lineas) for titulo, lineas in resultado.items()}


def contar(texto):
    """Cuenta filas completas del diario por la sección que debe resolverlas."""
    observaciones = Counter()
    for linea in texto.splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip("|").split("|")]
        if len(celdas) == 3 and all(celdas) and celdas[0] != "Sección":
            if not re.fullmatch(r"[: -]+", celdas[0]):
                observaciones[celdas[0]] += 1
    if not observaciones:
        raise ValueError("El diario no contiene observaciones completas.")
    return observaciones


def main():
    """Informa las secciones pendientes y devuelve error si falta alguna."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=RAIZ / "README.md")
    args = parser.parse_args()

    try:
        diario = RAIZ / "docs/diario_de_friccion.md"
        observaciones = contar(diario.read_text(encoding="utf-8"))
        titulos = secciones(args.readme.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"FALLA: {error}")
        return 1

    print(f"{sum(observaciones.values())} fricciones en {len(observaciones)} secciones.")
    faltantes = []
    for titulo, cantidad in observaciones.items():
        print(f"{titulo}: {cantidad}")
        if not titulos.get(normal(titulo), "").strip():
            faltantes.append(titulo)
    for titulo in faltantes:
        print(f"FALTA la sección {titulo} o su contenido")
    if not faltantes:
        print("El README tiene todas las secciones del diario.")
    return int(bool(faltantes))


if __name__ == "__main__":
    raise SystemExit(main())
