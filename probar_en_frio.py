"""Comprueba la guía desde un clon temporal y un entorno Python nuevo.

Uso desde la raíz, después de guardar los cambios en un commit:
    python probar_en_frio.py

El script no modifica el repositorio actual. Clona el commit local en una
carpeta temporal y sigue los bloques de instalación, pruebas y arranque.
"""

import json
import os
import re
import shlex
import socket
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from pathlib import Path


RAIZ = Path(__file__).resolve().parent


def ejecutar(comando, carpeta, paso, entorno=None):
    """Ejecuta un paso y muestra solo la salida necesaria para diagnosticar."""
    print(f"\n{paso}")
    resultado = subprocess.run(
        comando,
        cwd=carpeta,
        env=entorno,
        timeout=300,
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


def comandos_del_readme(texto, paso):
    """Lee argumentos de un bloque específico sin invocar un intérprete de shell."""
    bloque = re.search(rf"<!-- frio:{paso} -->\s*```bash\n(.*?)```", texto, re.S)
    if not bloque:
        raise RuntimeError(f"El README no contiene el bloque de {paso}")
    comandos = [shlex.split(linea) for linea in bloque[1].splitlines() if linea.strip()]
    if not comandos or any(comando[0] != "python" for comando in comandos):
        raise RuntimeError(f"El bloque de {paso} debe contener comandos Python")
    return comandos


def consultar(ruta, datos=None):
    """Lee una respuesta JSON de la instancia local de prueba."""
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    peticion = Request(
        f"http://127.0.0.1:8001{ruta}",
        data=cuerpo,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(peticion, timeout=2) as respuesta:
        return json.load(respuesta)


def comprobar_servicio(comando, clon, entorno):
    """Verifica salud y consulta, y detiene el proceso incluso si algo falla."""
    with socket.socket() as puerto:
        puerto.bind(("127.0.0.1", 8001))

    with subprocess.Popen(comando, cwd=clon, env=entorno) as servidor:
        try:
            limite = time.monotonic() + 30
            while True:
                if servidor.poll() is not None:
                    raise RuntimeError("La API terminó antes de responder")
                try:
                    salud = consultar("/salud")
                    break
                except URLError:
                    if time.monotonic() >= limite:
                        raise RuntimeError("La API no respondió en 30 segundos")
                    time.sleep(0.25)
            if salud.get("estado") != "ok" or salud.get("modo_rag") != "simulado":
                raise RuntimeError("La API no está saludable en modo simulado")
            print("PASA 4/5: arranque y salud")

            resultado = consultar("/consultas", {"pregunta": "¿Cuánto cuesta la sesión familiar?"})
            if (
                "55.000" not in resultado.get("respuesta", "")
                or "docs/corpus/sesion-familiar.md" not in resultado.get("fuentes", [])
            ):
                raise RuntimeError("La consulta no devolvió el precio y la fuente esperados")
            print("PASA 5/5: consulta con precio y fuente")
        finally:
            if servidor.poll() is None:
                servidor.terminate()
                try:
                    servidor.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    servidor.kill()
                    servidor.wait()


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
                "1/5: clonar el commit actual en una carpeta temporal",
            )

            texto = (clon / "README.md").read_text(encoding="utf-8")
            entorno = dict(os.environ)
            entorno.update(RAG_MODO="simulado", PERFIL_PROFESIONAL="fotografia")
            entorno.pop("GEMINI_API_KEY", None)
            entorno.pop("PYTHONPATH", None)

            instalacion = comandos_del_readme(texto, "instalacion")
            crear, *instalar = instalacion
            if crear != ["python", "-m", "venv", ".venv"] or not instalar:
                raise RuntimeError("La instalación debe crear .venv e instalar dependencias")
            ejecutar([sys.executable, *crear[1:]], clon, "Crear entorno virtual", entorno)
            python = clon / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            for comando in instalar:
                ejecutar([str(python), *comando[1:]], clon, "Instalar dependencias", entorno)
            print("PASA 2/5: instalación")

            for comando in comandos_del_readme(texto, "pruebas"):
                ejecutar([str(python), *comando[1:]], clon, "Ejecutar pruebas", entorno)
            print("PASA 3/5: pruebas")

            arranque, = comandos_del_readme(texto, "arranque")
            comprobar_servicio([str(python), *arranque[1:]], clon, entorno)

    except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
        print(f"\nFALLA instalación limpia: {error}")
        return 1

    print("\nPASA: 5 de 5 pasos de la instalación limpia.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
