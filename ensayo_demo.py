"""Ensaya el recorrido del Gate 3 con una agenda temporal."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter


PASOS = (
    ("01", "Salud de la API en modo simulado"),
    ("02", "Consulta documental con la fuente del profesor"),
    ("03", "Cupo disponible para la clase individual"),
    ("04", "Solicitud pendiente desde el chat"),
    ("05", "Aprobación sin clave denegada"),
    ("06", "Confirmación autorizada y cupo retirado"),
    ("07", "Abstención ante una pregunta sin evidencia"),
)

DATOS = {"servicio": "Clase individual", "fecha": "2026-12-10"}
FUENTE = "docs/corpus/profesor/clase-individual.md"


def comprobar(respuesta_http, codigo, **campos):
    """Verifica el estado HTTP y los campos que espera ese paso."""
    if respuesta_http.status_code != codigo:
        raise ValueError(f"HTTP {respuesta_http.status_code}, se esperaba {codigo}.")
    cuerpo = respuesta_http.json()
    for campo, esperado in campos.items():
        if cuerpo.get(campo) != esperado:
            raise ValueError(f"Valor inesperado en {campo}.")
    return cuerpo


def consultar(cliente, pregunta):
    return cliente.post("/consultas", json={"pregunta": pregunta})


def ensayar(cliente, clave):
    """Ejecuta siete pasos en orden y devuelve la evidencia observada."""
    mediciones = []
    inicio = perf_counter()

    def paso(indice, detalle):
        anterior = mediciones[-1][2] if mediciones else 0
        acumulado = perf_counter() - inicio
        mediciones.append((PASOS[indice], detalle, acumulado, acumulado - anterior))

    comprobar(cliente.get("/salud"), 200, estado="ok", modo_rag="simulado")
    paso(0, "La API respondió HTTP 200 en modo simulado.")

    consulta = comprobar(
        consultar(cliente, "¿Cuánto dura la clase individual?"), 200, fuentes=[FUENTE]
    )
    if "60 minutos" not in consulta["respuesta"]:
        raise ValueError("La respuesta documental no presentó la duración esperada.")
    paso(1, f"Respondió 60 minutos y citó `{FUENTE}`.")

    comprobar(cliente.get("/disponibilidad", params=DATOS), 200, horarios=["10:00:00"])
    paso(2, "La agenda mostró el cupo de las 10:00.")

    solicitud = comprobar(consultar(
        cliente, "Solicitar hora: Clase individual | 2026-12-10 | 10:00 | demo@example.invalid"
    ), 200, fuentes=[])
    partes = solicitud["respuesta"].split()
    if len(partes) < 2 or partes[0] != "Solicitud" or "pendiente" not in solicitud["respuesta"]:
        raise ValueError("El chat no devolvió una solicitud pendiente.")
    ruta = f"/solicitudes/{partes[1]}"
    comprobar(cliente.get(ruta), 200, estado="pendiente")
    paso(3, "El identificador devuelto por el chat permitió recuperar la solicitud pendiente.")

    decision = {"decision": "aprobar"}
    comprobar(cliente.post(f"{ruta}/decision", json=decision), 403)
    comprobar(cliente.get(ruta), 200, estado="pendiente")
    paso(4, "La API devolvió HTTP 403 y conservó el estado pendiente.")

    comprobar(cliente.post(
        f"{ruta}/decision", json=decision, headers={"X-Clave-Profesional": clave}
    ), 200, estado="confirmada")
    comprobar(cliente.get("/disponibilidad", params=DATOS), 200, horarios=[])
    paso(5, "La decisión autorizada confirmó la solicitud y retiró el cupo de la agenda.")

    comprobar(
        consultar(cliente, "¿Cuál es la dirección exacta del profesor?"),
        200,
        respuesta="No tengo información suficiente en los documentos para responder.",
        fuentes=[],
    )
    paso(6, "El asistente indicó que no tenía información y dejó vacías las fuentes.")
    return mediciones


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--respaldo", type=Path, help="Ruta opcional para guardar la evidencia.")
    args = parser.parse_args()

    # Fijamos el perfil antes de importar la API, que lee la configuración
    # al cargar sus módulos. La clave solo existe dentro de este proceso.
    clave = os.urandom(16).hex()
    os.environ.update(
        PERFIL_PROFESIONAL="profesor", RAG_MODO="simulado", CLAVE_PROFESIONAL=clave
    )
    from fastapi.testclient import TestClient
    from servicio import agenda, logica
    from servicio.main import app

    # El ensayo puede repetirse sin tocar citas ni registros de instalaciones previas.
    with TemporaryDirectory() as carpeta:
        logica.RAIZ = Path(carpeta)
        agenda.RUTA_AGENDA = Path(carpeta) / "agenda.sqlite3"
        with TestClient(app) as cliente:
            resultados = ensayar(cliente, clave)

    lineas = [
        "# Respaldo del ensayo de la demo",
        "",
        "Ensayo local con FastAPI, perfil profesor, modelo simulado y SQLite temporal.",
        "La ejecución en Docker y la presentación en vivo se comprueban por separado.",
        "",
        "| Paso | Comprobación | Resultado observado | Segundos |",
        "|---|---|---|---:|",
    ]
    for (numero, titulo), detalle, _, segundos in resultados:
        print(f"OK {numero} · {titulo} ({segundos:.3f} s)")
        lineas.append(f"| {numero} | {titulo} | {detalle} | {segundos:.3f} |")
    lineas.extend(["", f"Total del flujo automatizado: {resultados[-1][2]:.3f} segundos."])
    if args.respaldo:
        args.respaldo.write_text("\n".join(lineas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
