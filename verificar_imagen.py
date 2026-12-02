"""Verifica una imagen mediante un contenedor temporal de prueba."""

import argparse
import subprocess
import time
from pathlib import Path
from uuid import uuid4

import httpx2

from casos import CASOS, ejecutar_caso


def docker(*argumentos):
    """Ejecuta Docker sin utilizar un intérprete de comandos."""

    return subprocess.run(
        ["docker", *argumentos],
        capture_output=True,
        text=True,
    )


def esperar_api(base_url, segundos=45):
    """Espera el arranque de la API durante un tiempo limitado."""

    limite = time.monotonic() + segundos

    while time.monotonic() < limite:
        try:
            respuesta = httpx2.get(f"{base_url}/salud", timeout=2)
            if respuesta.status_code == 200:
                return True
        except httpx2.HTTPError:
            # Durante el arranque todavía puede no aceptar conexiones.
            pass

        time.sleep(0.5)

    return False


def esperar_salud(nombre, segundos=60):
    """Espera a que el HEALTHCHECK de Docker declare healthy."""

    limite = time.monotonic() + segundos
    plantilla = (
        "{{if .State.Health}}{{.State.Health.Status}}"
        "{{else}}sin healthcheck{{end}}"
    )

    while time.monotonic() < limite:
        resultado = docker("inspect", "--format", plantilla, nombre)

        if resultado.returncode != 0:
            return False

        estado = resultado.stdout.strip()

        if estado == "healthy":
            return True

        if estado in ("unhealthy", "sin healthcheck"):
            return False

        time.sleep(1)

    return False


def probar_casos(base_url, solo_http):
    """Ejecuta la tabla completa o la selección que no utiliza el RAG."""

    seleccionados = [
        caso
        for caso in CASOS
        if not solo_http
        or caso["id"] == "V-01"
        or caso["id"].startswith("I-")
    ]

    cumplidos = 0

    with httpx2.Client(base_url=base_url, timeout=120) as cliente:
        for caso in seleccionados:
            try:
                correcto, estado, _ = ejecutar_caso(cliente, caso)
                detalle = f"HTTP {estado}"
            except httpx2.HTTPError as error:
                correcto = False
                detalle = type(error).__name__

            resultado = "PASA" if correcto else "FALLA"
            print(f"  {resultado} {caso['id']}: {detalle}")
            cumplidos += int(correcto)

    return (
        cumplidos == len(seleccionados),
        f"{cumplidos} de {len(seleccionados)} casos seleccionados",
    )


def verificar(args):
    """Crea un contenedor propio, lo verifica y lo elimina al terminar."""

    # Un nombre único evita interferir con otros contenedores,
    # incluido nuestro servidor manual y open-webui.
    nombre = f"verificacion-asistente-{uuid4().hex[:8]}"
    base_url = f"http://127.0.0.1:{args.puerto}"
    resultados = []

    def registrar(identificador, correcto, detalle):
        """Muestra y conserva el resultado de una comprobación."""

        resultados.append(correcto)
        estado = "PASA" if correcto else "FALLA"
        print(f"{estado} {identificador}: {detalle}")

    imagen = docker("image", "inspect", args.imagen)
    registrar("IMG-1", imagen.returncode == 0, "La imagen existe.")

    if imagen.returncode != 0:
        return 1

    comando = [
        "run",
        "-d",
        "--name",
        nombre,
        "-p",
        f"127.0.0.1:{args.puerto}:8000",
    ]

    # En modo completo se proporcionan recursos al ejecutar.
    # No se incorporan credenciales ni el índice a la imagen.
    if not args.solo_http:
        comando.extend(["--env-file", str(args.env_file)])
        comando.extend([
            "--mount",
            f"type=volume,source={args.volumen_indice},target=/app/vectorstore",
        ])

    comando.append(args.imagen)

    try:
        arranque = docker(*comando)

        if arranque.returncode != 0:
            print(
                "No se pudo crear el contenedor. "
                "Comprueba el puerto y los recursos indicados."
            )
            return 1

        disponible = esperar_api(base_url)
        registrar("IMG-2", disponible, "La API responde en /salud.")

        if not disponible:
            return 1

        usuario = docker("exec", nombre, "id", "-u")
        uid = usuario.stdout.strip()

        # También comprobamos el éxito del comando: una salida vacía
        # por un error de ejecución nunca debe considerarse correcta.
        usuario_correcto = (
            usuario.returncode == 0
            and uid.isdigit()
            and int(uid) != 0
        )
        registrar("IMG-3", usuario_correcto, f"UID de ejecución: {uid}")

        archivos = docker(
            "exec",
            nombre,
            "python",
            "-c",
            (
                "from pathlib import Path; "
                "import sys; "
                "sys.exit(int(any("
                "Path(p).exists() for p in ('/app/.env', '/app/.git')"
                ")))"
            ),
        )
        registrar(
            "IMG-4",
            archivos.returncode == 0,
            "Ausencia de /app/.env y /app/.git.",
        )

        correcto, detalle = probar_casos(base_url, args.solo_http)
        registrar("IMG-5", correcto, detalle)

        registrar(
            "IMG-6",
            esperar_salud(nombre),
            "El HEALTHCHECK de Docker declara healthy.",
        )

        cumplidas = sum(resultados)
        print(f"\n{cumplidas} de 6 comprobaciones cumplidas")

        if args.solo_http:
            print(
                "Modo parcial: quedan pendientes las dos "
                "consultas documentales de la tabla."
            )

        return 0 if len(resultados) == 6 and all(resultados) else 1

    finally:
        # Eliminamos únicamente el contenedor creado por este script.
        # La limpieza también se intenta si hubo errores.
        limpieza = docker("rm", "-f", nombre)

        if limpieza.returncode != 0:
            print(
                f"No se pudo confirmar la limpieza de {nombre}. "
                "Revísalo con docker ps -a."
            )


def main():
    """Lee la imagen y las opciones de verificación."""

    parser = argparse.ArgumentParser(
        description="Verifica la imagen del asistente."
    )
    parser.add_argument("imagen")
    parser.add_argument("--solo-http", action="store_true")
    parser.add_argument("--puerto", type=int, default=8098)
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--volumen-indice")

    args = parser.parse_args()

    if not 1 <= args.puerto <= 65535:
        parser.error("El puerto debe estar entre 1 y 65535.")

    # Evitamos iniciar la prueba completa accidentalmente sin recursos.
    if not args.solo_http:
        if args.env_file is None or not args.env_file.is_file():
            parser.error("El modo completo requiere un --env-file existente.")

        if not args.volumen_indice:
            parser.error("El modo completo requiere --volumen-indice.")

        volumen = docker("volume", "inspect", args.volumen_indice)
        if volumen.returncode != 0:
            parser.error("El volumen del índice todavía no existe.")

    return verificar(args)


if __name__ == "__main__":
    raise SystemExit(main())