"""Revisa que el README permita instalar y comprobar el proyecto.

Uso desde la raíz del repositorio:
    python verificar_readme.py

Las ocho reglas comprueban las secciones que pide la guía del curso y
referencias concretas que necesita una persona que instala el proyecto.
"""

import re
import textwrap
from pathlib import Path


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
    encabezados = set(re.findall(r"^### (.+?)\s*$", texto, flags=re.MULTILINE))
    faltantes = [seccion for seccion in SECCIONES if seccion not in encabezados]
    if faltantes:
        return False, "faltan secciones: " + ", ".join(faltantes)
    return True, f"están las {len(SECCIONES)} secciones requeridas"


def revisar_requisitos(texto):
    """Comprueba que se indiquen herramientas y versiones necesarias."""
    fragmentos = ("Git", "Docker Compose", "Python 3.14.8", "8088")
    faltantes = [fragmento for fragmento in fragmentos if fragmento not in texto]
    if faltantes:
        return False, "no se indican: " + ", ".join(faltantes)
    return True, "herramientas, versión de Python y puerto documentados"


def revisar_instalacion(texto):
    """Comprueba los comandos para obtener y preparar el proyecto."""
    comandos = ("git clone", "cp .env.example .env", "docker compose build")
    faltantes = [comando for comando in comandos if comando not in texto]
    if faltantes:
        return False, "faltan instrucciones: " + ", ".join(faltantes)
    return True, "clonado, configuración inicial y construcción documentados"


def revisar_configuracion(texto):
    """Comprueba las variables de configuración y el cuidado de secretos."""
    nombres = ("GEMINI_API_KEY", "PERFIL_PROFESIONAL", "CLAVE_PROFESIONAL")
    faltantes = [nombre for nombre in nombres if nombre not in texto]
    clave_real = re.search(r"GEMINI_API_KEY\s*=\s*(?!tu_clave_real)[^\s`]+", texto)
    if faltantes:
        return False, "no se documentan: " + ", ".join(faltantes)
    if clave_real:
        return False, "parece haber una clave escrita directamente en el README"
    if ".env" not in texto or "no debe" not in texto.lower():
        return False, "falta indicar cómo proteger el archivo .env"
    return True, "variables documentadas y protección de .env indicada"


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


def revisar_pruebas(texto):
    """Comprueba instrucciones reproducibles y registros de curso enlazados."""
    comandos = (
        "python verificar_readme.py",
        "pytest -q",
        "python ejecutar_matriz.py",
        "python verificar_mitigaciones.py",
        "python verificar_decisiones.py",
        "python probar_en_frio.py",
    )
    faltantes = [comando for comando in comandos if comando not in texto]
    if faltantes:
        return False, "faltan comandos: " + ", ".join(faltantes)
    return True, "pruebas de código, matriz, mitigaciones y decisiones enlazadas"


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
        ("README-2", "requisitos", revisar_requisitos(texto)),
        ("README-3", "instalación", revisar_instalacion(texto)),
        ("README-4", "configuración", revisar_configuracion(texto)),
        ("README-5", "inicio", revisar_inicio(texto)),
        ("README-6", "verificación", revisar_verificacion(texto)),
        ("README-7", "pruebas", revisar_pruebas(texto)),
        ("README-8", "rutas y secretos", revisar_rutas_y_secretos(texto, raiz)),
    ]


def main():
    """Imprime el resultado y falla si una regla no se cumple."""
    try:
        comprobaciones = ejecutar_verificaciones()
    except OSError as error:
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
