"""Revisa que el README permita instalar y comprobar el proyecto.

Uso desde la raíz del repositorio:
    python verificar_readme.py

Las ocho reglas comprueban las secciones que pide la guía del curso y
referencias concretas que necesita una persona que instala el proyecto.
"""

import re
import subprocess
import sys
import textwrap
from pathlib import Path

from buscar_secretos import detectar_secretos
from contar_friccion import normal, secciones
from probar_en_frio import comandos_del_readme


RAIZ = Path(__file__).resolve().parent
README = RAIZ / "README.md"
SECCIONES = (
    "Descripción",
    "Requisitos",
    "Instalación",
    "Configuración",
    "Inicio",
    "Verificación",
    "Pruebas",
    "Decisiones técnicas",
    "Estructura",
    "Limitaciones",
    "Problemas frecuentes",
)


def revisar_secciones(texto):
    """Exige las once secciones de referencia de la guía del curso."""
    encabezados = secciones(texto)
    faltantes = [nombre for nombre in SECCIONES if not encabezados.get(normal(nombre), "").strip()]
    if faltantes:
        return False, "faltan secciones: " + ", ".join(faltantes)
    return True, f"están las {len(SECCIONES)} secciones requeridas"


def revisar_requisitos(texto, raiz=RAIZ):
    """Comprueba que se indiquen herramientas y versiones necesarias."""
    dockerfile = (raiz / "Dockerfile").read_text(encoding="utf-8")
    compose = (raiz / "compose.yml").read_text(encoding="utf-8")
    version = re.search(r"^FROM python:(\d+\.\d+\.\d+)", dockerfile, re.MULTILINE)
    puerto = re.search(r"127\.0\.0\.1:(\d+):", compose)
    if not version or not puerto:
        return False, "no se pudo identificar la versión o el puerto del contenedor"
    fragmentos = ("Git", "Docker Compose", f"Python {version[1]}", puerto[1])
    faltantes = [fragmento for fragmento in fragmentos if fragmento not in texto]
    if faltantes:
        return False, "no se indican: " + ", ".join(faltantes)
    return True, "herramientas, versión de Python y puerto documentados"


def revisar_instalacion(texto, raiz=RAIZ):
    """Comprueba los comandos para obtener y preparar el proyecto."""
    comandos = (
        "git clone", "cp .env.example .env", "docker compose build",
        "python -m venv .venv", "python -m pip install -r requirements-dev.txt",
    )
    faltantes = [comando for comando in comandos if comando not in texto]
    if faltantes:
        return False, "faltan instrucciones: " + ", ".join(faltantes)
    for ruta in (".env.example", "requirements-dev.txt", "requirements.txt"):
        if not (raiz / ruta).is_file():
            return False, f"no existe {ruta}"
    return True, "clonado, configuración y dependencias documentados"


def revisar_configuracion(texto, raiz=RAIZ):
    """Cruza las variables de ejemplo y señala asignaciones sensibles."""
    ejemplo = (raiz / ".env.example").read_text(encoding="utf-8")
    nombres = re.findall(r"^([A-Z_][A-Z_0-9]*)=", ejemplo, re.MULTILINE)
    faltantes = [nombre for nombre in (*nombres, "RAG_MODO") if nombre not in texto]
    if faltantes:
        return False, "no se documentan: " + ", ".join(faltantes)
    secretos = detectar_secretos(texto)
    if secretos:
        return False, "revisa las asignaciones de: " + ", ".join(secretos)
    return True, "variables de configuración documentadas sin credenciales"


def revisar_inicio(texto):
    """Comprueba arranque, dirección local y detención de servicios."""
    fragmentos = ("docker compose up", "localhost:8088", "docker compose down")
    faltantes = [fragmento for fragmento in fragmentos if fragmento not in texto]
    if faltantes:
        return False, "faltan: " + ", ".join(faltantes)
    return True, "arranque, dirección y detención documentados"


def revisar_verificacion(texto):
    """Comprueba la ruta de salud y una respuesta esperada."""
    if "/api/salud" not in texto:
        return False, "falta documentar el endpoint /api/salud"
    if '"estado":"ok"' not in texto:
        return False, 'falta documentar el estado saludable "estado":"ok"'
    return True, "endpoint y estado saludable documentados"


def revisar_pruebas(texto, raiz=RAIZ):
    """Comprueba instrucciones reproducibles y registros de curso enlazados."""
    comandos = (
        "python verificar_readme.py",
        "python contar_friccion.py --readme README.md",
        "pytest -q",
        "python ejecutar_matriz.py",
        "python verificar_mitigaciones.py",
        "python verificar_decisiones.py",
        "python probar_en_frio.py",
    )
    faltantes = [comando for comando in comandos if comando not in texto]
    if faltantes:
        return False, "faltan comandos: " + ", ".join(faltantes)
    for comando in comandos:
        archivo = comando.split()[1]
        if archivo.endswith(".py") and not (raiz / archivo).is_file():
            return False, f"no existe el script {archivo}"
    return True, "comandos de prueba documentados y scripts presentes"


def revisar_rutas_y_secretos(texto, raiz=RAIZ):
    """Confirma que las carpetas citadas existen y no se versiona .env."""
    rutas = ("servicio/", "frontend/", "docs/corpus/", "tests/", "compose.yml")
    faltantes = [ruta for ruta in rutas if not (raiz / ruta).exists()]
    if faltantes:
        return False, "faltan rutas: " + ", ".join(faltantes)
    no_documentadas = [ruta for ruta in rutas if ruta not in texto]
    if no_documentadas:
        return False, "README no describe: " + ", ".join(no_documentadas)

    gitignore = raiz / ".gitignore"
    if not gitignore.is_file() or ".env" not in gitignore.read_text(encoding="utf-8"):
        return False, ".gitignore no excluye .env"
    return True, "estructura presente y .env excluido por Git"


def ejecutar_verificaciones(texto=None, raiz=RAIZ):
    """Devuelve las ocho comprobaciones sin escribir archivos."""
    if texto is None:
        texto = (raiz / "README.md").read_text(encoding="utf-8")

    return [
        ("README-1", "secciones", revisar_secciones(texto)),
        ("README-2", "requisitos", revisar_requisitos(texto, raiz)),
        ("README-3", "instalación", revisar_instalacion(texto, raiz)),
        ("README-4", "configuración", revisar_configuracion(texto, raiz)),
        ("README-5", "inicio", revisar_inicio(texto)),
        ("README-6", "verificación", revisar_verificacion(texto)),
        ("README-7", "pruebas", revisar_pruebas(texto, raiz)),
        ("README-8", "rutas y secretos", revisar_rutas_y_secretos(texto, raiz)),
    ]


def comprobar_suite(texto):
    """Ejecuta el comando de la guía local sin lanzar un intérprete de shell."""
    comandos = comandos_del_readme(texto, "pruebas")
    if comandos != [["python", "-m", "pytest", "-q"]]:
        return False, "el bloque local debe ejecutar python -m pytest -q"
    resultado = subprocess.run(
        [sys.executable, *comandos[0][1:]], cwd=RAIZ, check=False, timeout=300
    )
    return resultado.returncode == 0, f"suite del README: código {resultado.returncode}"


def main():
    """Imprime el resultado y falla si una regla no se cumple."""
    try:
        texto = README.read_text(encoding="utf-8")
        comprobaciones = ejecutar_verificaciones(texto)
        # Las pruebas unitarias usan la inspección estática para evitar recursión.
        codigo, nombre, (correcta, evidencia) = comprobaciones[6]
        if correcta:
            correcta, resultado = comprobar_suite(texto)
            comprobaciones[6] = (codigo, nombre, (correcta, f"{evidencia}. {resultado}"))
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"FALLA al leer los archivos del README: {error}")
        return 1

    aprobadas = 0
    for codigo, nombre, (correcta, evidencia) in comprobaciones:
        marca = "PASA" if correcta else "FALLA"
        linea = f"{marca} {codigo} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 78, subsequent_indent="      "))
        aprobadas += correcta

    print(f"\n{aprobadas} de {len(comprobaciones)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(comprobaciones) else 1


if __name__ == "__main__":
    raise SystemExit(main())
