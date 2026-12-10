"""Comprueba la guía desde un clon temporal y un entorno Python nuevo.

Uso desde la raíz, después de guardar los cambios en un commit:
    python probar_en_frio.py

El script no modifica el repositorio actual. Clona el commit local en una
carpeta temporal, instala sus dependencias y ejecuta el verificador del README.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def ejecutar(comando, carpeta, paso):
    """Ejecuta un paso y muestra solo la salida necesaria para diagnosticar."""
    print(f"\n{paso}")
    resultado = subprocess.run(
        comando,
        cwd=carpeta,
        capture_output=True,
        text=True,
        check=False,
    )
    if resultado.returncode:
        # Conservamos el final de la salida para mostrar el error útil sin
        # inundar la terminal con todo el registro de instalación.
        salida = (resultado.stdout + resultado.stderr).splitlines()
        for linea in salida[-20:]:
            print(linea)
        raise RuntimeError(f"Falló el paso: {paso}")
    print("PASA")


def comprobar_arbol_limpio():
    """Evita probar un clon que omita cambios aún no guardados en Git."""
    resultado = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=True,
    )
    if resultado.stdout.strip():
        raise RuntimeError(
            "Hay cambios sin guardar en Git. Haz el commit y vuelve a ejecutar "
            "este comando para probar exactamente ese commit."
        )


def main():
    """Clona el commit actual, prepara el entorno e informa el resultado."""
    if shutil.which("git") is None:
        print("FALLA: instala Git para realizar el clon limpio.")
        return 1

    try:
        comprobar_arbol_limpio()
        with tempfile.TemporaryDirectory(prefix="asistente-frio-") as temporal:
            clon = Path(temporal) / "asistente-agendamiento"
            ejecutar(
                ["git", "clone", "--no-hardlinks", "--no-local", str(RAIZ), str(clon)],
                RAIZ,
                "Clonar el commit actual en una carpeta temporal",
            )

            entorno = clon / ".venv-frio"
            ejecutar(
                [sys.executable, "-m", "venv", str(entorno)],
                clon,
                "Crear un entorno virtual nuevo",
            )

            python = entorno / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            ejecutar(
                [str(python), "-m", "pip", "install", "-r", "requirements.txt"],
                clon,
                "Instalar las dependencias declaradas",
            )
            ejecutar(
                [str(python), "verificar_readme.py"],
                clon,
                "Verificar README, estructura y configuración",
            )

    except (OSError, subprocess.CalledProcessError, RuntimeError) as error:
        print(f"\nFALLA instalación limpia: {error}")
        return 1

    print("\nPASA: clon limpio, entorno nuevo y dependencias instaladas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
