"""Comprueba el tiempo asignado y la secuencia del guion de defensa."""

import re
from pathlib import Path

from ensayo_demo import PASOS


def comprobar_guion(texto):
    """Devuelve las diferencias entre el guion y el ensayo."""
    intervalos = re.findall(
        r"^## (\d+):([0-5]\d)–(\d+):([0-5]\d) · ",
        texto,
        flags=re.MULTILINE,
    )
    errores = []
    anterior = 0
    for minuto, segundo, minuto_fin, segundo_fin in intervalos:
        inicio = int(minuto) * 60 + int(segundo)
        fin = int(minuto_fin) * 60 + int(segundo_fin)
        if inicio != anterior or fin <= inicio:
            errores.append("Hay un salto, un solapamiento o un tramo de duración inválida.")
            break
        anterior = fin
    if len(intervalos) != 5 or anterior != 480:
        errores.append("El guion debe asignar ocho minutos a cinco secciones.")

    # Revisamos solo la tabla de la demostración para detectar pasos
    # repetidos, omitidos o presentados en un orden distinto al ensayo.
    demo = re.search(r"^## .* · Demostración\n([\s\S]*?)(?=^## |\Z)", texto, re.M)
    ids = re.findall(r"^\| (\d+) \|", demo.group(1), re.M) if demo else []
    if ids != [identificador for identificador, _ in PASOS]:
        errores.append("La tabla de la demo debe seguir el orden del ensayo.")
    return errores


def main():
    ruta = Path(__file__).resolve().parent / "docs" / "defensa.md"
    errores = comprobar_guion(ruta.read_text(encoding="utf-8"))
    if errores:
        for error in errores:
            print(f"FALLA · {error}")
        return 1

    print("OK · Cinco secciones continuas, ocho minutos y siete pasos en orden.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
