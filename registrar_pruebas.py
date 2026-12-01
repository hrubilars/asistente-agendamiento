"""Ejecuta los casos por HTTP y guarda la evidencia en Markdown."""

import sys
from datetime import datetime
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso


RUTA_REPORTE = Path(__file__).resolve().parent / "docs/registro_pruebas.md"


def verificar_cobertura(casos):
    """Comprueba los mínimos exigidos antes de ejecutar las pruebas."""

    problemas = []
    validos = [caso for caso in casos if caso["id"].startswith("V-")]
    invalidos = [caso for caso in casos if caso["id"].startswith("I-")]

    if len(validos) < 3:
        problemas.append("Se requieren al menos tres casos válidos.")

    if len(invalidos) < 5:
        problemas.append("Se requieren al menos cinco casos inválidos.")

    # No basta con tener muchos casos: deben cubrir estos tres estados.
    estados = {caso["estado"] for caso in invalidos}
    for estado in (404, 405, 422):
        if estado not in estados:
            problemas.append(f"Falta un caso inválido para HTTP {estado}.")

    identificadores = [caso["id"] for caso in casos]
    if len(identificadores) != len(set(identificadores)):
        problemas.append("Existen identificadores de caso repetidos.")

    return problemas


def celda(texto):
    """Evita que un texto rompa las columnas de la tabla Markdown."""

    return str(texto).replace("|", "/").replace("\n", " ")


def registrar(base_url):
    """Ejecuta la tabla contra el servidor y escribe sus resultados."""

    resultados = []

    # La espera considera que las consultas válidas usan el RAG real.
    with httpx2.Client(base_url=base_url, timeout=120) as cliente:
        for caso in CASOS:
            try:
                correcto, estado, _ = ejecutar_caso(cliente, caso)
                observacion = (
                    "Estado y fragmento esperado correctos."
                    if correcto
                    else "No coincide el estado o el fragmento esperado."
                )
            except httpx2.HTTPError as error:
                # Un fallo de comunicación también queda registrado.
                # No guardamos mensajes internos ni cuerpos de respuesta.
                correcto = False
                estado = "Sin respuesta"
                observacion = type(error).__name__

            resultados.append((caso, correcto, estado, observacion))
            resultado = "PASA" if correcto else "FALLA"
            print(f"{resultado} {caso['id']}: {caso['descripcion']}")

    cumplidos = sum(int(correcto) for _, correcto, _, _ in resultados)
    fecha = datetime.now().astimezone().isoformat(timespec="seconds")

    lineas = [
        "# Registro de pruebas de la API",
        "",
        f"- Fecha: {fecha}",
        f"- Servicio probado: {base_url}",
        "- Cliente: httpx2, mediante peticiones HTTP reales.",
        f"- Resultado: {cumplidos} de {len(resultados)} casos cumplidos.",
        "",
        "Los casos válidos de consulta utilizan el RAG del servicio.",
        "El cumplimiento comprueba el estado HTTP y un fragmento estable",
        "de la respuesta; no sustituye la evaluación de calidad del RAG.",
        "",
        "| Caso | Descripción | Petición | Esperado | Obtenido | Resultado | Observación |",
        "|---|---|---|---|---|---|---|",
    ]

    for caso, correcto, estado, observacion in resultados:
        resultado = "PASA" if correcto else "FALLA"
        peticion = f"{caso['metodo']} {caso['ruta']}"

        valores = (
            caso["id"],
            caso["descripcion"],
            peticion,
            caso["estado"],
            estado,
            resultado,
            observacion,
        )
        lineas.append("| " + " | ".join(celda(v) for v in valores) + " |")

    # Creamos docs/ si no existe y reemplazamos el reporte anterior.
    # El archivo siempre representa esta ejecución, incluso si falla.
    RUTA_REPORTE.parent.mkdir(parents=True, exist_ok=True)
    RUTA_REPORTE.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    print(f"\nRegistro guardado en: {RUTA_REPORTE}")
    print(f"Resultado: {cumplidos} de {len(resultados)} casos cumplidos")

    return cumplidos == len(resultados)


def main():
    """Valida la cobertura y permite configurar la dirección del servidor."""

    problemas = verificar_cobertura(CASOS)
    if problemas:
        for problema in problemas:
            print(f"ERROR: {problema}")
        return 1

    base_url = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "http://127.0.0.1:8000"
    )

    return 0 if registrar(base_url) else 1


if __name__ == "__main__":
    raise SystemExit(main())