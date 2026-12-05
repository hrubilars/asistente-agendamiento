"""Genera el registro de ejecución simulada del Core 41."""

import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import ejecutar_escenarios as ee
import verificar_ejecucion as ve


REGISTRO = Path("docs/registro_ejecucion.md")
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"
COMPOSE = ("docker", "compose", "-f", "compose.yml", "-f", "compose.pruebas.yml")

SECCIONES_MANUALES = """## Qué se observó

[COMPLETAR]

## Qué no se probó

[COMPLETAR]

## Siguiente paso

[COMPLETAR]
"""


def comando(*args):
    return subprocess.run(
        args, check=True, capture_output=True, text=True
    ).stdout.strip()


def commit_del_codigo():
    cambios = comando(
        "git", "status", "--porcelain", "--", ".",
        f":(exclude){REGISTRO.as_posix()}",
    )
    if cambios:
        raise ValueError("Confirma los cambios del proyecto antes de generar el registro.")
    return comando("git", "rev-parse", "--short", "HEAD")


def imagenes():
    salida = comando(
        *COMPOSE, "ps", "--format", "{{.Service}} {{.Image}} ({{.Health}})"
    )
    if not salida:
        raise ValueError("Levanta Docker Compose en modo simulado antes de continuar.")
    return ", ".join(salida.splitlines())


def pruebas_automaticas():
    salida = comando(sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider")
    resultado = re.search(r"\b(\d+) passed\b", salida)
    if not resultado:
        raise ValueError("No se encontró el total de pruebas aprobadas en pytest.")
    return int(resultado.group(1))


def zona_automatica():
    commit = commit_del_codigo()
    imagenes_activas = imagenes()
    if ve.main() != 0:
        raise ValueError("El verificador del bloque 40 debe dar 5 de 5.")

    resultados = ee.correr()
    ve.escenarios_cumplen(resultados)
    aprobadas = pruebas_automaticas()
    iteraciones = ve.leer_bitacora()
    conservadas = sum(decision == "conservar" for _, _, decision in iteraciones)
    fecha = datetime.now(timezone.utc)
    total = len(resultados)

    lineas = [
        "## Ejecución", "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Fecha (UTC) | {fecha:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit} (sin cambios) |",
        f"| Python | {platform.python_version()} |",
        f"| Imágenes | {imagenes_activas} |",
        "", "## Componentes", "",
        "| Componente | Modo | Detalle |",
        "|---|---|---|",
        "| Interfaz web | real | Nginx en Docker Compose |",
        "| API | real | FastAPI accesible a través de Nginx |",
        "| Recuperación | simulado | AlmacenSimulado con datos en memoria |",
        "| Modelo | simulado | ModeloSimulado sin llamadas a Gemini |",
        "", "## Resultados", "",
        f"- Escenarios: {total} de {total} cumplidos (por la interfaz).",
        f"- Pruebas automáticas: {aprobadas} pasan, 0 fallan.",
        f"- Ajustes: {len(iteraciones)} iteraciones, {conservadas} conservadas "
        "(ver docs/bitacora_ajustes.md).",
        "",
        "| Escenario | Categoría | Resultado |",
        "|---|---|---|",
    ]
    lineas.extend(f"| {fila['id']} | {fila['categoria']} | pasa |" for fila in resultados)
    return "\n".join(lineas)


def guardar(zona):
    bloque = f"{INICIO}\n{zona}\n{FIN}"
    if REGISTRO.exists():
        previo = REGISTRO.read_text(encoding="utf-8")
        antes, inicio, resto = previo.partition(INICIO)
        _, fin, despues = resto.partition(FIN)
        if not inicio or not fin or previo.count(INICIO) != 1 or previo.count(FIN) != 1:
            raise ValueError("El registro existente tiene marcas automáticas incompletas o duplicadas.")
        texto = f"{antes}{bloque}{despues}"
    else:
        texto = f"# Registro de ejecución\n\n{bloque}\n\n{SECCIONES_MANUALES}"
    REGISTRO.write_text(texto, encoding="utf-8")


def main():
    try:
        guardar(zona_automatica())
    except subprocess.CalledProcessError as error:
        print(f"Registro no generado: falló {error.cmd[0]} con código {error.returncode}.")
        return 1
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Registro no generado: {error}")
        return 1
    print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())