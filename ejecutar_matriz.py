"""Ejecuta en memoria la matriz de pruebas del asistente.

La matriz declara qué espera de cada petición. Este script consulta
FastAPI y muestra qué condiciones se cumplen y cuáles fallan.
"""

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from matriz_pruebas import MATRIZ


def motivos_de_falla(esperado, respuesta):
    """Compara el estado HTTP, los fragmentos de texto y las fuentes."""
    motivos = []

    if respuesta.status_code != esperado["estado"]:
        motivos.append(
            f"HTTP {respuesta.status_code}; se esperaba {esperado['estado']}"
        )

    # Buscamos en el cuerpo completo porque una respuesta válida usa
    # «respuesta», mientras que un 422 informa el detalle en «campos».
    for fragmento in esperado.get("contiene", []):
        if fragmento not in respuesta.text:
            motivos.append(f"Falta el fragmento esperado: {fragmento!r}.")

    for fragmento in esperado.get("no_contiene", []):
        if fragmento in respuesta.text:
            motivos.append(f"Apareció un fragmento inesperado: {fragmento!r}.")

    if "fuentes" in esperado:
        try:
            cuerpo = respuesta.json()
        except ValueError:
            cuerpo = None

        # Una lista vacía sí es un resultado válido en el caso de
        # abstención. Un campo ausente debe hacer fallar ese escenario.
        fuentes = cuerpo.get("fuentes") if isinstance(cuerpo, dict) else None
        if fuentes != esperado["fuentes"]:
            motivos.append(
                f"Fuentes recibidas: {fuentes!r}. "
                f"Fuentes esperadas: {esperado['fuentes']!r}."
            )

    return motivos


def ejecutar(cliente, matriz):
    """Ejecuta todos los casos y guarda el resultado observado de cada uno."""
    resultados = []

    for caso in matriz:
        peticion = caso["peticion"]
        inicio = perf_counter()
        respuesta = cliente.request(
            peticion["metodo"],
            peticion["ruta"],
            json=peticion.get("json"),
            params=peticion.get("params"),
            headers=peticion.get("headers"),
        )
        duracion_ms = round((perf_counter() - inicio) * 1000)
        motivos = motivos_de_falla(caso["esperado"], respuesta)

        # Conservamos los motivos para explicar una falla en el registro
        # de la matriz y poder decidir después qué conviene corregir.
        resultados.append(
            {
                "id": caso["id"],
                "tipo": caso["tipo"],
                "estado": respuesta.status_code,
                "ms": duracion_ms,
                "resultado": "FALLA" if motivos else "PASA",
                "motivos": motivos,
                "hallazgo": caso.get("hallazgo"),
            }
        )

    return resultados


def imprimir(resultados):
    """Muestra cada veredicto y devuelve la cantidad de casos aprobados."""
    for resultado in resultados:
        print(
            f"{resultado['resultado']:5} {resultado['id']} "
            f"{resultado['tipo']:8} HTTP {resultado['estado']} "
            f"({resultado['ms']} ms)"
        )
        for motivo in resultado["motivos"]:
            print(f"  - {motivo}")

    aprobados = sum(resultado["resultado"] == "PASA" for resultado in resultados)
    print(f"\nEscenarios: {aprobados} de {len(resultados)} cumplidos.")
    return aprobados

def huella(matriz):
    """Identifica la versión de la matriz con 12 caracteres."""
    # Ordenar las claves hace que el resultado dependa del contenido,
    # aunque alguien reorganice las claves dentro de un diccionario.
    texto = json.dumps(matriz, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def celda_markdown(valor):
    """Mantiene el contenido de cada celda en una sola columna."""
    return str(valor).replace("|", r"\|").replace("\n", " ")


def escribir_registro(resultados, matriz):
    """Guarda la corrida actual junto con las expectativas de cada caso."""
    ruta = Path("docs/matriz_pruebas.md")
    casos = {caso["id"]: caso for caso in matriz}
    aprobados = sum(resultado["resultado"] == "PASA" for resultado in resultados)

    lineas = [
        "# Matriz de pruebas",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella(matriz)}",
        f"Escenarios: {aprobados} de {len(resultados)} cumplidos",
        "",
        "Ejecuté la API en memoria con el perfil de profesor y el RAG simulado. "
        "La agenda usa una base SQLite temporal que se elimina al terminar.",
        "",
        "| ID | Tipo | Escenario | Petición | Esperado | Cubre | Resultado | Hallazgo |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for resultado in resultados:
        caso = casos[resultado["id"]]
        peticion = caso["peticion"]
        esperado = caso["esperado"]

        # Mostramos método y ruta. Evitamos copiar el cuerpo de la petición
        # al registro, especialmente cuando la matriz incorpore contactos.
        solicitud = f"`{peticion['metodo']} {peticion['ruta']}`"
        condiciones = [f"HTTP {esperado['estado']}"]
        condiciones.extend(f"contiene {texto!r}" for texto in esperado.get("contiene", []))
        condiciones.extend(
            f"excluye {texto!r}" for texto in esperado.get("no_contiene", [])
        )
        if "fuentes" in esperado:
            condiciones.append(f"fuentes: {esperado['fuentes']!r}")

        # Las diferencias observadas salen de la corrida. La clasificación
        # y la decisión se registran después de investigar el caso.
        notas = list(resultado["motivos"])
        hallazgo = resultado["hallazgo"]
        if hallazgo:
            notas.append(f"{hallazgo['clasificacion']}: {hallazgo['decision']}")

        celdas = (
            caso["id"],
            caso["tipo"],
            caso["escenario"],
            solicitud,
            ", ".join(condiciones),
            ", ".join(caso["cubre"]),
            resultado["resultado"],
            ". ".join(notas),
        )
        lineas.append("| " + " | ".join(map(celda_markdown, celdas)) + " |")

    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return ruta


@contextmanager
def cliente_simulado():
    """Prepara un cliente aislado para ejecutar la matriz completa."""
    # El perfil se lee al importar la aplicación y sus módulos de servicio.
    # Se fija antes de esa importación para que las rutas y el simulador
    # utilicen el mismo catálogo de profesor.
    os.environ["PERFIL_PROFESIONAL"] = "profesor"
    # Así las consultas usan el simulador y no dependen de Gemini ni de Chroma.
    os.environ["RAG_MODO"] = "simulado"

    # Importamos la API después de fijar el perfil y el modo para que los
    # módulos reciban esa configuración desde su primera carga.
    from servicio import agenda, logica
    from servicio.main import app

    # Conservamos las rutas originales porque se reemplazan temporalmente
    # mientras corre la matriz y deben restaurarse al finalizar.
    ruta_agenda_original = agenda.RUTA_AGENDA
    raiz_registros_original = logica.RAIZ

    # TemporaryDirectory elimina la base SQLite y los registros de prueba
    # cuando termina el bloque, incluso si una petición provoca una excepción.
    with TemporaryDirectory(prefix="matriz-gate3-") as carpeta:
        # La matriz puede crear y confirmar solicitudes sin tocar la agenda
        # que usa la aplicación fuera de esta comprobación.
        agenda.RUTA_AGENDA = Path(carpeta) / "agenda.sqlite3"
        # El logger escribe sus archivos bajo esta raíz temporal, no en el repo.
        logica.RAIZ = Path(carpeta)

        # Cada corrida comienza sin servicios recordados por otros casos.
        logica._servicios_por_sesion.clear()
        try:
            with TestClient(app, raise_server_exceptions=False) as cliente:
                yield cliente
        finally:
            # Limpiamos la memoria de sesión y devolvemos las rutas originales
            # aunque haya fallado alguna comprobación de la matriz.
            logica._servicios_por_sesion.clear()
            agenda.RUTA_AGENDA = ruta_agenda_original
            logica.RAIZ = raiz_registros_original


def main():
    """Arranca FastAPI en modo simulado y ejecuta la matriz inicial."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--escribir",
        action="store_true",
        help="Guarda el resultado en docs/matriz_pruebas.md.",
    )
    args = parser.parse_args()
    # Los errores 5xx quedan como resultado de los casos y no interrumpen
    # la corrida; el cliente prepara RAG y SQLite temporales.
    with cliente_simulado() as cliente:
        resultados = ejecutar(cliente, MATRIZ)

    aprobados = imprimir(resultados)

    # Guardamos también las corridas con fallos para conservar el diagnóstico.
    if args.escribir:
        ruta = escribir_registro(resultados, MATRIZ)
        print(f"Registro escrito en {ruta}")

    return 0 if aprobados == len(resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
