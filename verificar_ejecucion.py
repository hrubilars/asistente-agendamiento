"""Verifica la ejecución HTTP simulada y la coherencia de su bitácora."""

import re
from pathlib import Path

import requests

import ejecutar_escenarios as ee


BITACORA = Path(__file__).resolve().parent / "docs/bitacora_ajustes.md"
COLUMNAS = ("Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión")
CATEGORIAS_OBLIGATORIAS = {"fuera de alcance", "error esperado", "control"}


def escenarios_completos():
    ids = [caso["id"] for caso in ee.ESCENARIOS]
    categorias = {caso["categoria"] for caso in ee.ESCENARIOS}
    faltantes = CATEGORIAS_OBLIGATORIAS - categorias
    if len(ids) < 10 or len(categorias) < 4:
        raise ValueError("Se requieren al menos 10 escenarios y 4 categorías.")
    if len(set(ids)) != len(ids):
        raise ValueError("Hay identificadores de escenario repetidos.")
    if faltantes:
        raise ValueError(f"Faltan categorías obligatorias: {', '.join(sorted(faltantes))}.")
    return f"{len(ids)} escenarios en {len(categorias)} categorías"


def leer_cifra(texto):
    coincidencia = re.fullmatch(r"([0-9]+) de ([0-9]+)", texto)
    if coincidencia is None:
        raise ValueError(f"Cifra inválida: {texto!r}. Usa el formato '9 de 12'.")
    cumplidos, total = map(int, coincidencia.groups())
    if not 0 <= cumplidos <= total or total == 0:
        raise ValueError(f"Cifra fuera de rango: {texto!r}.")
    return cumplidos, total


def leer_bitacora():
    filas = []
    encabezado = False
    for linea in BITACORA.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            if filas:
                break
            continue

        celdas = tuple(celda.strip() for celda in linea.strip().strip("|").split("|"))
        if not encabezado:
            encabezado = celdas == COLUMNAS
            continue
        if all(celda and set(celda) <= set("-:") for celda in celdas):
            continue
        if len(celdas) != len(COLUMNAS) or not all(celdas):
            raise ValueError("Cada iteración debe tener las siete columnas completas.")

        numero, _, _, _, antes, despues, decision = celdas
        if decision not in {"conservar", "descartar"}:
            raise ValueError(f"Iteración {numero}: usa 'conservar' o 'descartar'.")
        cifras_antes = leer_cifra(antes)
        cifras_despues = leer_cifra(despues)
        if cifras_antes[1] != cifras_despues[1]:
            raise ValueError(f"Iteración {numero}: compara el mismo total de escenarios.")
        filas.append((cifras_antes, cifras_despues, decision))

    if not encabezado:
        raise ValueError("No se encontró la tabla de iteraciones de la bitácora.")
    return filas


def bitacora_completa():
    filas = leer_bitacora()
    if len(filas) < 2:
        raise ValueError("La bitácora debe documentar al menos dos iteraciones.")
    mejoras = sum(
        despues[0] > antes[0] for antes, despues, decision in filas
        if decision == "conservar"
    )
    if not mejoras:
        raise ValueError("La bitácora debe incluir al menos una mejora conservada.")
    return f"{len(filas)} iteraciones, {mejoras} con mejora conservada"


def solucion_responde():
    respuesta = requests.get(f"{ee.BASE}/salud-frontend", timeout=5)
    if respuesta.status_code != 200 or respuesta.text.strip() != "ok":
        raise ValueError("/salud-frontend no devolvió HTTP 200 y el texto 'ok'.")
    ee.comprobar_modo()
    return "la interfaz responde y Nginx alcanza la API en modo simulado"


def escenarios_cumplen(resultados):
    fallas = [resultado["id"] for resultado in resultados if resultado["motivos"]]
    total = len(resultados)
    if fallas:
        raise ValueError(f"{total - len(fallas)} de {total}; fallan {', '.join(fallas)}.")
    return f"{total} de {total} escenarios cumplidos"


def repetible_y_coherente(primera, segunda):
    if ee.firma(primera) != ee.firma(segunda):
        raise ValueError("Las dos corridas dieron resultados distintos.")
    conservadas = [despues for _, despues, decision in leer_bitacora() if decision == "conservar"]
    if not conservadas:
        raise ValueError("La bitácora no tiene una iteración conservada.")
    cumplidos = sum(not resultado["motivos"] for resultado in primera)
    total = len(primera)
    anotados, total_anotado = conservadas[-1]
    if (anotados, total_anotado) != (cumplidos, total):
        raise ValueError(
            f"La bitácora dice {anotados} de {total_anotado} y la corrida da {cumplidos} de {total}."
        )
    return f"dos corridas iguales; {cumplidos} de {total} como en la bitácora"


def informar(codigo, descripcion, comprobar):
    try:
        evidencia = comprobar()
    except requests.RequestException as error:
        print(f"FALLA {codigo} {descripcion} -> fallo HTTP: {type(error).__name__}")
        return False
    except (OSError, ValueError, RuntimeError) as error:
        print(f"FALLA {codigo} {descripcion} -> {error}")
        return False
    print(f"PASA  {codigo} {descripcion} -> {evidencia}")
    return True


def main():
    aprobadas = informar("EJE-1", "escenarios completos", escenarios_completos)
    aprobadas += informar("EJE-2", "bitácora de ajustes", bitacora_completa)
    if informar("EJE-3", "la solución responde", solucion_responde):
        aprobadas += 1
        primera = []

        def correr_y_comprobar():
            primera.extend(ee.correr())
            return escenarios_cumplen(primera)

        aprobadas += informar("EJE-4", "los escenarios se cumplen", correr_y_comprobar)
        if primera:
            aprobadas += informar(
                "EJE-5", "repetible y coherente con la bitácora",
                lambda: repetible_y_coherente(primera, ee.correr()),
            )
    print(f"\n{aprobadas} de 5 comprobaciones cumplidas")
    return 0 if aprobadas == 5 else 1


if __name__ == "__main__":
    raise SystemExit(main())
