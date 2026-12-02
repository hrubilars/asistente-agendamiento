"""Comprueba reglas básicas del Dockerfile sin construir la imagen."""

import re
import shlex
import sys
from pathlib import Path


def leer_instrucciones(ruta):
    """Une líneas continuadas y extrae las instrucciones del archivo."""

    texto = ruta.read_text(encoding="utf-8")

    # Una barra invertida al final permite escribir una instrucción
    # en varias líneas. Aquí la reconstruimos como una sola.
    texto = texto.replace("\\\n", " ")
    instrucciones = []

    for linea in texto.splitlines():
        linea = linea.strip()

        if not linea or linea.startswith("#"):
            continue

        partes = linea.split(maxsplit=1)
        nombre = partes[0].upper()
        argumentos = partes[1] if len(partes) == 2 else ""
        instrucciones.append((nombre, argumentos))

    return instrucciones


def comprobar_base(instrucciones):
    """Rechaza una imagen sin etiqueta o etiquetada como latest."""

    bases = [
        argumentos
        for nombre, argumentos in instrucciones
        if nombre == "FROM"
    ]

    if not bases:
        return False, "No existe FROM."

    imagen = bases[0].split()[0]
    etiqueta = imagen.rsplit("/", 1)[-1].partition(":")[2]

    correcto = bool(etiqueta) and etiqueta != "latest"
    return correcto, f"Imagen base: {imagen}"


def comprobar_orden(instrucciones):
    """Comprueba requirements, instalación y copia de código, en ese orden."""

    requisitos = None
    instalacion = None
    codigo = None

    for posicion, (nombre, argumentos) in enumerate(instrucciones):
        if nombre == "COPY":
            if "requirements.txt" in argumentos:
                if requisitos is None:
                    requisitos = posicion
            elif codigo is None:
                codigo = posicion

        if nombre == "RUN" and "pip install" in argumentos:
            if instalacion is None:
                instalacion = posicion

    # Los tres pasos deben existir y respetar el orden.
    correcto = (
        requisitos is not None
        and instalacion is not None
        and codigo is not None
        and requisitos < instalacion < codigo
    )

    return correcto, "Orden esperado: requirements → instalación → código."


def comprobar_escucha(instrucciones):
    """Busca la dirección de escucha en el comando de arranque."""

    correcto = any(
        nombre in ("CMD", "ENTRYPOINT")
        and "0.0.0.0" in argumentos
        for nombre, argumentos in instrucciones
    )

    return correcto, "El arranque debe incluir 0.0.0.0."


def comprobar_usuario(instrucciones):
    """Revisa el último usuario declarado para la ejecución."""

    usuarios = [
        argumentos
        for nombre, argumentos in instrucciones
        if nombre == "USER"
    ]

    if not usuarios:
        return False, "Falta USER; se utilizaría el usuario predeterminado."

    usuario = usuarios[-1].split()[0].split(":")[0]
    correcto = usuario not in ("root", "0")

    return correcto, f"Usuario declarado: {usuario}"


def comprobar_variables(instrucciones):
    """Detecta nombres de posibles secretos en ENV o ARG."""

    sospechosos = []
    patron = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)

    for nombre, argumentos in instrucciones:
        if nombre not in ("ENV", "ARG"):
            continue

        partes = shlex.split(argumentos)

        # Admite ENV NOMBRE=valor y el formato antiguo ENV NOMBRE valor.
        if partes and "=" not in partes[0]:
            nombres = [partes[0]]
        else:
            nombres = [
                parte.split("=", 1)[0]
                for parte in partes
                if "=" in parte
            ]

        sospechosos.extend(
            variable for variable in nombres if patron.search(variable)
        )

    correcto = not sospechosos
    detalle = (
        f"Variables sospechosas: {sospechosos}"
        if sospechosos
        else "Sin nombres de secretos en ENV o ARG."
    )

    return correcto, detalle


def comprobar_ignore(ruta):
    """Comprueba exclusiones mínimas del contexto de construcción."""

    if not ruta.is_file():
        return False, "No existe .dockerignore."

    exclusiones = {
        linea.strip().rstrip("/")
        for linea in ruta.read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.strip().startswith("#")
    }

    # Revisamos tanto venv como .venv porque pueden existir
    # con cualquiera de esos nombres durante el desarrollo.
    necesarias = {".env", ".git", "venv", ".venv"}
    faltantes = sorted(necesarias - exclusiones)

    return (
        not faltantes,
        f"Faltan exclusiones: {faltantes}"
        if faltantes
        else "Exclusiones mínimas presentes.",
    )


def comprobar_salud(instrucciones):
    """Exige una comprobación de salud activa."""

    correcto = any(
        nombre == "HEALTHCHECK"
        and argumentos.strip().upper() != "NONE"
        for nombre, argumentos in instrucciones
    )

    return correcto, "Debe existir HEALTHCHECK y no estar desactivado."


def verificar(ruta):
    """Ejecuta las siete comprobaciones y muestra su evidencia."""

    instrucciones = leer_instrucciones(ruta)

    comprobaciones = [
        ("DF-1", comprobar_base(instrucciones)),
        ("DF-2", comprobar_orden(instrucciones)),
        ("DF-3", comprobar_escucha(instrucciones)),
        ("DF-4", comprobar_usuario(instrucciones)),
        ("DF-5", comprobar_variables(instrucciones)),
        ("DF-6", comprobar_ignore(ruta.parent / ".dockerignore")),
        ("DF-7", comprobar_salud(instrucciones)),
    ]

    cumplidas = 0

    for identificador, (correcto, detalle) in comprobaciones:
        resultado = "PASA" if correcto else "FALLA"
        print(f"{resultado} {identificador}: {detalle}")
        cumplidas += int(correcto)

    print(f"\n{cumplidas} de {len(comprobaciones)} reglas cumplidas")
    return cumplidas == len(comprobaciones)


def main():
    """Permite indicar otro Dockerfile como argumento."""

    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "Dockerfile")

    if not ruta.is_file():
        print(f"No se encontró el archivo: {ruta}")
        return 1

    return 0 if verificar(ruta) else 1


if __name__ == "__main__":
    raise SystemExit(main())