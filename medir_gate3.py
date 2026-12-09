"""Registra tiempos y respuestas del banco documental para revisar CA-09 y CA-10."""

import argparse
import json
from time import perf_counter
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from casos_recuperacion import CASOS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default="http://localhost:8088/api")
    args = parser.parse_args()
    base = args.base.rstrip("/")

    # Comprobamos el modo una vez, antes de cronometrar las consultas.
    with urlopen(f"{base}/salud", timeout=5) as respuesta:
        salud = json.load(respuesta)
    if salud.get("modo_rag") != "real":
        parser.exit(1, "Levanta el perfil fotografía con el RAG real antes de medir.\n")

    for caso in CASOS:
        peticion = Request(
            f"{base}/consultas",
            data=json.dumps({"pregunta": caso["pregunta"]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        inicio = perf_counter()
        estado = None
        cuerpo = {}
        error = None
        try:
            with urlopen(peticion, timeout=125) as respuesta:
                estado = respuesta.status
                cuerpo = json.load(respuesta)
        except HTTPError as fallo:
            estado = fallo.code
            error = "Error HTTP"
        except (URLError, TimeoutError, ValueError) as fallo:
            error = type(fallo).__name__

        # Registramos también las fallas y dejamos el juicio factual para
        # la revisión manual. Una cita presente no garantiza una buena respuesta.
        print(json.dumps({
            "id": caso["id"],
            "segundos": round(perf_counter() - inicio, 3),
            "http": estado,
            "respuesta": cuerpo.get("respuesta"),
            "fuentes": cuerpo.get("fuentes"),
            "fuentes_esperadas": caso["fuentes_esperadas"],
            "error": error,
        }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
