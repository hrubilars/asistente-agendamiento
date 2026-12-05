"""Verifica la matriz de pruebas y su evidencia según el Bloque 42.

La corrida vuelve a ejecutar los casos contra FastAPI en modo simulado.
La trazabilidad se comprueba con los requisitos de la ficha del proyecto.
"""

import os
import re
from pathlib import Path

from fastapi.testclient import TestClient

from ejecutar_matriz import ejecutar, huella
from matriz_pruebas import MATRIZ


FICHA = Path("docs/ficha_diseno_funcional.md")
REGISTRO = Path("docs/matriz_pruebas.md")
CODIGO_FICHA = re.compile(r"\b(?:RF|RNF|CA)-\d{2}\b")
TIPOS = {"valido", "invalido", "borde"}
CAMPOS = {"id", "tipo", "escenario", "peticion", "esperado", "cubre"}


def estructura(matriz):
    """MAT-1. Exige al menos cuatro casos, con los tres tipos e IDs únicos."""
    if len(matriz) < 4:
        return False, "se necesitan al menos cuatro escenarios"

    for caso in matriz:
        faltan = CAMPOS - caso.keys()
        if faltan:
            return False, f"{caso.get('id', 'Caso sin ID')}: faltan {', '.join(sorted(faltan))}"

        peticion = caso["peticion"]
        if not isinstance(peticion, dict) or not all(
            peticion.get(campo) for campo in ("metodo", "ruta")
        ):
            return False, f"{caso['id']}: la petición debe tener método y ruta"

    ids = [caso["id"] for caso in matriz]
    if len(ids) != len(set(ids)):
        return False, "hay identificadores repetidos"

    if {caso["tipo"] for caso in matriz} != TIPOS:
        return False, "deben estar los tipos valido, invalido y borde"

    return True, f"{len(matriz)} escenarios con los tres tipos"


def esperado_verificable(matriz):
    """MAT-2. Exige un estado HTTP y una condición sobre la respuesta."""
    for caso in matriz:
        esperado = caso["esperado"]
        # Una lista de fuentes vacía es una condición válida: permite
        # comprobar la abstención y detectar citas que no deberían aparecer.
        if not isinstance(esperado, dict) or not isinstance(esperado.get("estado"), int):
            return False, f"{caso['id']}: falta el estado HTTP esperado"

        if not (
            esperado.get("contiene")
            or esperado.get("no_contiene")
            or "fuentes" in esperado
        ):
            return False, f"{caso['id']}: falta comprobar el contenido de la respuesta"

    return True, "cada caso comprueba el estado y el contenido"


def trazabilidad(matriz):
    """MAT-3. Comprueba las referencias y la cobertura de los imprescindibles."""
    texto = FICHA.read_text(encoding="utf-8")
    codigos = set(CODIGO_FICHA.findall(texto))
    alcance = re.search(r"^Imprescindible:\s*([^\n]+)", texto, re.MULTILINE)
    if alcance is None:
        return False, "la ficha no identifica los requisitos imprescindibles"

    # Leemos los imprescindibles desde la ficha para que un cambio de
    # alcance se refleje en la verificación sin mantener otra lista a mano.
    imprescindibles = set(CODIGO_FICHA.findall(alcance.group(1)))
    cubiertos = set()

    for caso in matriz:
        referencias = set(caso["cubre"])
        if not referencias:
            return False, f"{caso['id']}: falta indicar qué requisito o criterio cubre"
        desconocidos = referencias - codigos
        if desconocidos:
            return False, f"{caso['id']}: referencias desconocidas {', '.join(sorted(desconocidos))}"
        cubiertos.update(referencias)

    pendientes = imprescindibles - cubiertos
    if pendientes:
        return False, f"faltan escenarios para {', '.join(sorted(pendientes))}"

    return True, "todos los requisitos imprescindibles tienen cobertura"


def registro_vigente(matriz):
    """MAT-4. Comprueba que el registro corresponda a la matriz actual."""
    texto = REGISTRO.read_text(encoding="utf-8")
    coincidencia = re.search(
        r"^Huella de la matriz: ([0-9a-f]{12})$", texto, re.MULTILINE
    )
    actual = huella(matriz)

    # Si cambia cualquier caso o su hallazgo, hay que volver a ejecutar
    # la matriz con --escribir para que el registro refleje ese cambio.
    if not coincidencia or coincidencia.group(1) != actual:
        return False, "la huella no coincide; regenera el registro con --escribir"

    return True, f"el registro coincide con la matriz {actual}"


def fallas_clasificadas(resultados):
    """MAT-5. Acepta solo limitaciones con una decisión documentada."""
    problemas = []
    for resultado in resultados:
        if resultado["resultado"] == "PASA":
            continue

        hallazgo = resultado["hallazgo"] or {}
        clasificacion = hallazgo.get("clasificacion")
        decision = hallazgo.get("decision", "").strip()

        # Una expectativa incorrecta o un defecto abierto debe corregirse.
        # Si la falla se acepta como limitación, hay que explicar la decisión.
        if clasificacion != "limitacion" or len(decision) < 20:
            problemas.append(f"{resultado['id']}: {clasificacion or 'falla sin clasificar'}")

    if problemas:
        return False, ", ".join(problemas)

    return True, "las fallas, si las hay, tienen una limitación documentada"


def sin_errores_5xx(resultados):
    """MAT-6. Detecta errores internos, incluso si se anotó un hallazgo."""
    errores = [fila["id"] for fila in resultados if 500 <= fila["estado"] < 600]
    if errores:
        return False, f"errores 5xx en {', '.join(errores)}"
    return True, "ningún escenario devolvió un error 5xx"


def informar(codigo, nombre, comprobacion):
    """Imprime una línea y devuelve si la comprobación pasó."""
    valido, detalle = comprobacion
    marca = "PASA " if valido else "FALLA"
    print(f"{marca} {codigo} {nombre} -> {detalle}")
    return valido


def main():
    """Valida el diseño de la matriz y vuelve a ejecutar sus peticiones."""
    valida = informar("MAT-1", "estructura", estructura(MATRIZ))
    if not valida:
        # Una matriz mal formada no siempre se puede ejecutar.
        return 1

    os.environ["RAG_MODO"] = "simulado"
    from servicio.main import app

    with TestClient(app, raise_server_exceptions=False) as cliente:
        resultados = ejecutar(cliente, MATRIZ)

    try:
        comprobaciones = (
            ("MAT-2", "esperado claro", esperado_verificable(MATRIZ)),
            ("MAT-3", "trazabilidad", trazabilidad(MATRIZ)),
            ("MAT-4", "registro vigente", registro_vigente(MATRIZ)),
            ("MAT-5", "fallas clasificadas", fallas_clasificadas(resultados)),
            ("MAT-6", "sin errores 5xx", sin_errores_5xx(resultados)),
        )
    except OSError as error:
        print(f"FALLA al leer la ficha o el registro: {error}")
        return 1

    aprobadas = 1
    for codigo, nombre, comprobacion in comprobaciones:
        aprobadas += informar(codigo, nombre, comprobacion)

    print(f"\n{aprobadas} de 6 comprobaciones cumplidas")
    return 0 if aprobadas == 6 else 1


if __name__ == "__main__":
    raise SystemExit(main())