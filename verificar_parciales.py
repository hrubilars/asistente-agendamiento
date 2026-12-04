"""Verifica el plan y las pruebas parciales del bloque 39."""

import ast
import subprocess
import sys
from pathlib import Path


PLAN = Path("docs/pruebas_parciales.md")
COLUMNAS = [
    "Componente",
    "Entrada",
    "Salida",
    "Doble",
    "Archivo",
    "Defecto introducido",
    "Detectado",
]

# Estos módulos no deben utilizarse directamente en pruebas parciales.
# Las dependencias externas se sustituyen mediante dobles.
MODULOS_PROHIBIDOS = {
    "requests", "httpx", "httpx2", "socket",
    "urllib", "docker", "subprocess", "dotenv",
}


def leer_plan():
    """Convierte la tabla Markdown en filas con nombres de columna."""
    if not PLAN.is_file():
        raise ValueError(f"No existe {PLAN}.")

    filas = []
    encabezado = False

    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue

        celdas = [
            celda.strip()
            for celda in linea.strip().strip("|").split("|")
        ]

        if celdas == COLUMNAS:
            encabezado = True
            continue

        # La fila de guiones separa el encabezado de los datos.
        if all(set(celda) <= set("-: ") for celda in celdas):
            continue

        if len(celdas) != len(COLUMNAS):
            raise ValueError("Una fila no tiene las siete columnas.")

        filas.append(dict(zip(COLUMNAS, celdas)))

    if not encabezado:
        raise ValueError("El encabezado no coincide con el solicitado.")

    return filas


def comprobar_plan(filas):
    """Comprueba cantidad, contenido y existencia de los archivos."""
    if len(filas) < 4:
        return False, "Se necesitan al menos cuatro componentes."

    for fila in filas:
        if any(not fila[columna] for columna in COLUMNAS[:5]):
            return False, "Hay columnas descriptivas vacías."

        archivo = Path(fila["Archivo"])
        if not archivo.is_file():
            return False, f"No existe {archivo}."

    return True, f"{len(filas)} componentes con archivos existentes."


def comprobar_cantidad(filas):
    """Exige tres pruebas y al menos una de contrato por archivo."""
    for fila in filas:
        archivo = Path(fila["Archivo"])
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))

        # Contamos funciones de prueba, no fixtures ni auxiliares.
        nombres = [
            nodo.name
            for nodo in arbol.body
            if isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef))
            and nodo.name.startswith("test_")
        ]

        if len(nombres) < 3:
            return False, f"{archivo}: menos de tres pruebas."

        if not any(nombre.startswith("test_contrato") for nombre in nombres):
            return False, f"{archivo}: falta una prueba de contrato."

    return True, "Todos los archivos tienen tres pruebas o más y contrato."


def comprobar_aislamiento(filas):
    """Busca accesos directos incompatibles con pruebas aisladas."""
    for fila in filas:
        archivo = Path(fila["Archivo"])
        arbol = ast.parse(archivo.read_text(encoding="utf-8"))

        for nodo in ast.walk(arbol):
            modulos = []

            if isinstance(nodo, ast.Import):
                modulos = [alias.name for alias in nodo.names]

            elif isinstance(nodo, ast.ImportFrom):
                modulos = [nodo.module or ""]

                # También detecta: from servicio import main.
                if nodo.module == "servicio":
                    modulos += [
                        f"servicio.{alias.name}" for alias in nodo.names
                    ]

            for modulo in modulos:
                if (
                    modulo.split(".")[0] in MODULOS_PROHIBIDOS
                    or modulo == "servicio.main"
                ):
                    return False, f"{archivo}: importación de {modulo}."

            if isinstance(nodo, ast.Name) and nodo.id == "TestClient":
                return False, f"{archivo}: utiliza TestClient."

            if isinstance(nodo, ast.Attribute):
                # monkeypatch.setenv/delenv están permitidos.
                if nodo.attr in {"getenv", "environ"}:
                    return False, f"{archivo}: acceso directo al entorno."

    return True, "Sin accesos directos prohibidos en los archivos revisados."


def comprobar_ejecucion(filas):
    """Ejecuta los archivos declarados en una única corrida de pytest."""
    archivos = list(dict.fromkeys(fila["Archivo"] for fila in filas))

    resultado = subprocess.run(
        [sys.executable, "-m", "pytest", *archivos, "-q", "--tb=short"],
        capture_output=True,
        text=True,
        timeout=120,
    )

    # Mostramos el resultado real; no escribimos una cifra predeterminada.
    print(resultado.stdout)

    if resultado.returncode != 0:
        return False, "pytest no terminó correctamente."

    return True, "La suite declarada pasa."


def comprobar_defectos(filas):
    """Comprueba que el plan tenga los resultados de los ensayos."""
    for fila in filas:
        if not fila["Defecto introducido"]:
            return False, f"{fila['Componente']}: falta describir el defecto."

        if fila["Detectado"].lower() not in {"sí", "si"}:
            return False, f"{fila['Componente']}: detección pendiente."

    return True, f"{len(filas)} defectos registrados como detectados."


def main():
    """Informa cada condición y falla si alguna no se cumple."""
    try:
        filas = leer_plan()
    except (OSError, ValueError) as error:
        print(f"FALLA PAR-1: {error}")
        return 1

    comprobaciones = [
        ("PAR-1", comprobar_plan),
        ("PAR-2", comprobar_cantidad),
        ("PAR-3", comprobar_aislamiento),
        ("PAR-4", comprobar_ejecucion),
        ("PAR-5", comprobar_defectos),
    ]

    cumplidas = 0

    for identificador, comprobar in comprobaciones:
        try:
            correcto, detalle = comprobar(filas)
        except Exception as error:
            correcto = False
            detalle = f"No se pudo comprobar: {type(error).__name__}."

        estado = "PASA" if correcto else "FALLA"
        print(f"{estado} {identificador}: {detalle}")
        cumplidas += int(correcto)

    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas.")
    return 0 if cumplidas == len(comprobaciones) else 1


if __name__ == "__main__":
    raise SystemExit(main())