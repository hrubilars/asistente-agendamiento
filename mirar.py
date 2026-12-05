"""Inspecciona una petición a la API del asistente en modo simulado."""

import argparse
import json
import os

from fastapi.testclient import TestClient


def main():
    """Envía una petición y muestra lo que respondió FastAPI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metodo", help="Método HTTP, por ejemplo POST.")
    parser.add_argument("ruta", help="Ruta de FastAPI, por ejemplo /consultas.")
    parser.add_argument("cuerpo", nargs="?", help="Cuerpo JSON opcional.")
    args = parser.parse_args()

    # Si el JSON está mal escrito en la terminal, avisamos antes de enviar
    # la petición. Así podemos distinguir ese error de un 422 de la API.
    try:
        cuerpo = json.loads(args.cuerpo) if args.cuerpo is not None else None
    except json.JSONDecodeError as error:
        parser.error(f"El cuerpo no es JSON válido: {error.msg}.")

    # Usamos el mismo modo que el ejecutor de la matriz para que el
    # diagnóstico reproduzca la consulta sin abrir Chroma ni llamar a Gemini.
    os.environ["RAG_MODO"] = "simulado"
    from servicio.main import app

    with TestClient(app, raise_server_exceptions=False) as cliente:
        respuesta = cliente.request(args.metodo.upper(), args.ruta, json=cuerpo)

    print(f"HTTP {respuesta.status_code}")
    try:
        print(json.dumps(respuesta.json(), ensure_ascii=False, indent=2))
    except ValueError:
        # Si el servicio devuelve texto, lo mostramos tal como llegó.
        print(respuesta.text)

    # Un 422 también puede ser la respuesta que vinimos a inspeccionar.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())