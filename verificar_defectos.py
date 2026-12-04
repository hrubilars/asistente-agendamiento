"""Comprueba si las pruebas detectan un cambio deliberado.

Uso:
    python verificar_defectos.py ARCHIVO TEXTO_ACTUAL TEXTO_NUEVO PRUEBA

El cambio se aplica únicamente en una copia temporal del proyecto.
No realiza commits ni modifica los archivos originales.
"""

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


# Evitamos copiar dependencias, credenciales, índices y registros.
# Las pruebas parciales deben funcionar sin estos recursos.
IGNORAR = shutil.ignore_patterns(
    ".git",
    "venv",
    ".venv",
    ".venv-viejo",
    "node_modules",
    "dist",
    "__pycache__",
    ".pytest_cache",
    ".env",
    ".env.*",
    "credenciales.json",
    "vectorstore",
    "logs",
    ".local",
)


def ejecutar_pruebas(carpeta, archivo):
    """Ejecuta el archivo de pruebas con el mismo Python del entorno."""
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            archivo,
            "-q",
            "--tb=short",
        ],
        cwd=carpeta,
        capture_output=True,
        text=True,
        timeout=120,
    )


def verificar(archivo, viejo, nuevo, prueba):
    """Verifica la línea de base y prueba el defecto sobre una copia."""
    raiz = Path.cwd()

    # Las rutas deben identificar archivos dentro de este proyecto.
    for nombre in (archivo, prueba):
        ruta = (raiz / nombre).resolve()

        if not ruta.is_relative_to(raiz) or not ruta.is_file():
            print(f"ERROR: archivo inexistente o fuera del proyecto: {nombre}")
            return 2

    if viejo == nuevo or not viejo:
        print("ERROR: el cambio debe reemplazar un texto no vacío por otro distinto.")
        return 2

    original = (raiz / archivo).read_text(encoding="utf-8")
    coincidencias = original.count(viejo)

    # Un fragmento ambiguo podría modificar más de una instrucción.
    if coincidencias != 1:
        print(f"ERROR: el texto aparece {coincidencias} veces en {archivo}.")
        print("Utiliza un fragmento que aparezca exactamente una vez.")
        return 2

    # Antes de introducir un defecto, la prueba original debe pasar.
    base = ejecutar_pruebas(raiz, prueba)

    if base.returncode != 0:
        print("ERROR: las pruebas originales no pasan.")
        print(base.stdout)
        print("Corrige la línea de base antes de probar el defecto.")
        return 2

    # Al salir de este bloque, Python elimina la carpeta temporal.
    with tempfile.TemporaryDirectory(prefix="defecto-ia-") as temporal:
        copia = Path(temporal) / "proyecto"

        shutil.copytree(
            raiz,
            copia,
            ignore=IGNORAR,
            symlinks=True,
        )

        destino = copia / archivo

        # Solo escribimos dentro de la copia.
        destino.write_text(
            original.replace(viejo, nuevo, 1),
            encoding="utf-8",
        )

        resultado = ejecutar_pruebas(copia, prueba)

    print(f"\nArchivo: {archivo}")
    print(f"Pruebas: {prueba}")

    # pytest utiliza código 1 cuando hay pruebas fallidas.
    # Un error de colección o de ejecución no cuenta como detección.
    fallos = re.findall(
        r"^FAILED (.+)$",
        resultado.stdout,
        flags=re.MULTILINE,
    )

    if resultado.returncode == 1 and fallos:
        print(f"DETECTADO: {len(fallos)} prueba(s) fallaron.")
        for fallo in fallos:
            print(f"  {fallo}")
        print("El archivo original permanece intacto.")
        return 0

    if resultado.returncode == 0:
        print("NO DETECTADO: las pruebas siguieron pasando.")
        return 1

    print("ERROR: no se pudo evaluar el defecto correctamente.")
    print(resultado.stdout)
    print(resultado.stderr)
    return 2


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        raise SystemExit(2)

    try:
        codigo = verificar(*sys.argv[1:])
    except subprocess.TimeoutExpired:
        print("ERROR: las pruebas superaron el tiempo de espera.")
        codigo = 2

    raise SystemExit(codigo)