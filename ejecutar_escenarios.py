"""Ejecuta escenarios por HTTP y guarda los resultados observados."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

import requests

from escenarios import ESCENARIOS


BASE = "http://127.0.0.1:8088"


def comprobar_modo():
    """Impide ejecutar esta batería contra el modelo real."""
    respuesta = requests.get(f"{BASE}/api/salud", timeout=5)
    respuesta.raise_for_status()
    datos = respuesta.json()

    if datos.get("estado") != "ok" or datos.get("modo_rag") != "simulado":
        raise RuntimeError(
            "Esta batería exige una API saludable en modo simulado."
        )


def ejecutar_caso(caso):
    """Ejecuta una petición y reúne todos los incumplimientos."""
    inicio = perf_counter()
    motivos = []
    estado = None
    cuerpo = None

    try:
        respuesta = requests.request(
            caso["metodo"],
            BASE + caso["ruta"],
            json=caso.get("json"),
            timeout=15,
        )
        estado = respuesta.status_code

        # Algunos endpoints devuelven texto y otros JSON.
        try:
            cuerpo = respuesta.json()
        except ValueError:
            cuerpo = respuesta.text.strip()

        if estado != caso["estado"]:
            motivos.append(
                f"HTTP {estado}; se esperaba {caso['estado']}"
            )

        # Para consultas, buscamos fragmentos en la respuesta del asistente.
        # Para salud del frontend, buscamos en el texto del endpoint.
        texto = (
            cuerpo.get("respuesta", "")
            if isinstance(cuerpo, dict)
            else str(cuerpo)
        )

        for fragmento in caso.get("contiene", []):
            if fragmento not in texto:
                motivos.append(f"Falta el fragmento esperado: {fragmento!r}")

        if "respuesta_exacta" in caso:
            if texto != caso["respuesta_exacta"]:
                motivos.append("La respuesta no coincide con la esperada.")

        # Comparamos solo los campos declarados, sin exigir que sean los únicos.
        for campo, esperado in caso.get("json_esperado", {}).items():
            if not isinstance(cuerpo, dict) or cuerpo.get(campo) != esperado:
                motivos.append(f"Campo {campo!r} distinto del esperado.")

        if "fuentes" in caso:
            fuentes = cuerpo.get("fuentes") if isinstance(cuerpo, dict) else None
            if fuentes != caso["fuentes"]:
                motivos.append("Las fuentes no coinciden con las esperadas.")

        # Toda consulta exitosa debe respetar el contrato del backend.
        if caso["ruta"] == "/api/consultas" and estado == 200:
            if not isinstance(cuerpo, dict):
                motivos.append("La consulta no devolvió un objeto JSON.")
            else:
                if not isinstance(cuerpo.get("respuesta"), str):
                    motivos.append("respuesta debe ser texto.")

                fuentes = cuerpo.get("fuentes")
                if not isinstance(fuentes, list) or not all(
                    isinstance(fuente, str) for fuente in fuentes
                ):
                    motivos.append("fuentes debe ser una lista de textos.")

    except requests.RequestException as error:
        # Registramos el tipo, sin copiar detalles internos de la petición.
        motivos.append(f"Fallo de comunicación: {type(error).__name__}")

    return {
        "id": caso["id"],
        "categoria": caso["categoria"],
        "descripcion": caso["descripcion"],
        "estado": estado,
        "cuerpo": cuerpo,
        "motivos": motivos,
        "tiempo_ms": round((perf_counter() - inicio) * 1000, 2),
    }


def correr():
    """Comprueba el modo antes de cada corrida completa."""
    comprobar_modo()
    return [ejecutar_caso(caso) for caso in ESCENARIOS]


def firma(resultados):
    """Compara resultados funcionales; excluye los tiempos variables."""
    return [
        (
            resultado["id"],
            resultado["estado"],
            resultado["cuerpo"],
            resultado["motivos"],
        )
        for resultado in resultados
    ]


def mostrar(resultados):
    """Informa los fallos sin detenerse en el primero."""
    for resultado in resultados:
        estado = "PASA" if not resultado["motivos"] else "FALLA"
        print(
            f"{estado} {resultado['id']}: "
            f"{resultado['descripcion']} "
            f"(HTTP {resultado['estado']})"
        )
        for motivo in resultado["motivos"]:
            print(f"  - {motivo}")

    correctos = sum(not resultado["motivos"] for resultado in resultados)
    print(f"\n{correctos} de {len(resultados)} escenarios cumplidos.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dos-veces", action="store_true")
    args = parser.parse_args()

    primera = correr()
    mostrar(primera)

    segunda = correr() if args.dos_veces else None
    repetible = firma(primera) == firma(segunda) if segunda is not None else None

    if segunda is not None:
        print(f"Dos corridas iguales: {'sí' if repetible else 'NO'}")

    # Conservamos los hechos de esta ejecución, sin sobrescribir anteriores.
    fecha = datetime.now(timezone.utc)
    carpeta = Path("docs/evaluaciones")
    carpeta.mkdir(parents=True, exist_ok=True)
    archivo = carpeta / (
        f"escenarios-{fecha.strftime('%Y%m%dT%H%M%S%fZ')}.json"
    )

    archivo.write_text(
        json.dumps(
            {
                "timestamp": fecha.isoformat(),
                "modo": "simulado",
                "primera_corrida": primera,
                "segunda_corrida": segunda,
                "repetible": repetible,
            },
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )
    print(f"Registro guardado: {archivo}")

    correcto = all(not resultado["motivos"] for resultado in primera)
    if segunda is not None:
        correcto = correcto and repetible

    return 0 if correcto else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (requests.RequestException, ValueError, RuntimeError) as error:
        print(
            "No se pudo iniciar la evaluación: "
            f"{type(error).__name__}. Comprueba la API y su modo simulado."
        )
        raise SystemExit(2)