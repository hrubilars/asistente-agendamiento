"""Ejecuta las comprobaciones del Gate 3 y genera el informe de preentrega."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

from rubrica_gate3 import CRITERIOS, ENTREGABLES, NO_COMPENSABLES, UMBRAL
from verificar_registro import sin_secretos


RAIZ = Path(__file__).resolve().parent
PENDIENTE = "PENDIENTE"
PASA = "PASA"
FALLA = "FALLA"
NO_APLICA = "NO APLICA"
# Revisamos formatos concretos para evitar confundir nombres de variables
# y ejemplos de configuración con valores de credenciales.
PATRON_CLAVE = re.compile(
    r"AIza[0-9A-Za-z_-]{35}|(?m:^CLAVE_PROFESIONAL=[0-9a-f]{64}$)"
)


def ejecutar(*comando, timeout=120):
    """Ejecuta una comprobación y comunica su estado sin volcar su salida."""
    try:
        resultado = subprocess.run(
            comando, cwd=RAIZ, capture_output=True, timeout=timeout, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return FALLA
    return PASA if resultado.returncode == 0 else FALLA


def presente(*rutas):
    """Comprueba que cada archivo esperado exista y tenga contenido."""
    return PASA if all(
        (RAIZ / ruta).is_file() and (RAIZ / ruta).stat().st_size for ruta in rutas
    ) else FALLA


def verificar_secretos():
    """Revisa rutas sensibles y patrones conocidos en archivos de entrega."""
    try:
        rutas = subprocess.check_output(
            ("git", "ls-files", "-z"), cwd=RAIZ, text=True,
        ).strip("\0").split("\0")
        for ruta in rutas:
            archivo = RAIZ / ruta
            if archivo.name == "credenciales.json":
                return FALLA
            if archivo.name.startswith(".env") and archivo.name != ".env.example":
                return FALLA
            if archivo.is_file() and archivo.suffix in {
                ".py", ".md", ".json", ".jsonl", ".txt", ".yml", ".yaml",
            }:
                if PATRON_CLAVE.search(archivo.read_text(encoding="utf-8")):
                    return FALLA
    except (OSError, subprocess.CalledProcessError, UnicodeError):
        return FALLA

    return PASA


def comprobar_stack():
    """Comprueba que Compose tiene ambos servicios en ejecución."""
    try:
        resultado = subprocess.run(
            ["docker", "compose", "ps", "--status", "running", "--services"],
            cwd=RAIZ, capture_output=True, text=True, timeout=15, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return FALLA
    return PASA if {"api", "frontend"} <= set(resultado.stdout.split()) else FALLA


def reunir_evidencias(con_docker, con_frio=False):
    """Reutiliza las pruebas existentes y deja visibles las verificaciones humanas."""
    def python(*argumentos):
        return ejecutar(sys.executable, *argumentos)

    try:
        sin_secretos((RAIZ / "docs/registro_ejecucion.md").read_text(encoding="utf-8"))
        registro = PASA
    except (OSError, ValueError, subprocess.CalledProcessError):
        registro = FALLA

    return {
        "ficha": presente("docs/ficha_diseno_funcional.md", "docs/diagrama_arquitectura_gate3.drawio"),
        "decisiones": python("verificar_decisiones.py"),
        "frio": ejecutar(sys.executable, "probar_en_frio.py", timeout=900)
        if con_frio else PENDIENTE,
        "demo": python("ensayo_demo.py"),
        "stack": comprobar_stack() if con_docker else PENDIENTE,
        "ejecucion": python("verificar_ejecucion.py") if con_docker else PENDIENTE,
        "mitigaciones": python("verificar_mitigaciones.py"),
        "ia": python("-m", "pytest", "-q", "test_consumo_rag.py", "test_integracion_seguridad_rag.py"),
        "servicio": python("-m", "pytest", "-q", "tests/test_api.py", "tests/test_agenda.py"),
        "api_md": presente("docs/api.md"),
        "dockerfile": python("verificar_dockerfile.py"),
        "compose": ejecutar("docker", "compose", "config", "--quiet")
        if con_docker else PENDIENTE,
        "pytest": python("-m", "pytest", "-q"),
        "matriz": python("verificar_matriz.py"),
        "parciales": python("verificar_parciales.py"),
        "riesgos": python("verificar_riesgos.py"),
        "secretos": verificar_secretos(),
        "registro": registro,
        "readme": python("verificar_readme.py"),
        # La profesora eximió la revisión cruzada para esta entrega.
        "transferencia": NO_APLICA,
        "guion": python("medir_guion.py"),
        "respaldo": presente("docs/demo_respaldo.md"),
    }


def construir_informe(evidencias):
    """Resume los puntos respaldados y los controles todavía abiertos."""
    lineas = [
        "# Verificación del Gate 3", "",
        "Estimación de preentrega basada en comprobaciones del repositorio.",
        "Las comprobaciones de presencia solo acreditan que existe el archivo.",
        "La revisión cruzada está exenta. C7 se calcula con el README.",
        "",
        "| Criterio | Resultado de las comprobaciones | Puntos respaldados |",
        "|---|---|---:|",
    ]
    puntos = 0
    for criterio in CRITERIOS:
        fuentes = criterio["fuentes"]
        aplicables = [fuente for fuente in fuentes if evidencias[fuente] != NO_APLICA]
        aprobadas = sum(evidencias[fuente] == PASA for fuente in aplicables)
        parcial = criterio["peso"] * aprobadas / len(aplicables) if aplicables else 0
        puntos += parcial
        detalle = ", ".join(f"{f}: {evidencias[f]}" for f in fuentes)
        lineas.append(
            f"| {criterio['id']} · {criterio['nombre']} | {detalle} | {parcial:.2f} |"
        )

    lineas.extend(["", f"Puntaje técnico respaldado por los controles aplicables: {puntos:.2f}/100. Umbral: {UMBRAL}/100.",
                   "", "## Condiciones no compensables propuestas", ""])
    condiciones = []
    for condicion in NO_COMPENSABLES:
        estados = [evidencias[f] for f in condicion["fuentes"]]
        estado = FALLA if FALLA in estados else PASA
        if estado != FALLA and (PENDIENTE in estados or "evaluador" in condicion):
            estado = PENDIENTE
        condiciones.append(estado)
        nota = f" {condicion['evaluador']}" if "evaluador" in condicion else ""
        lineas.append(f"- **{condicion['id']} · {estado}.** {condicion['nombre']}.{nota}")

    lineas.extend(["", "## Entregables", ""])
    for nombre, rutas in ENTREGABLES:
        lineas.append(f"- **{nombre} · {presente(*rutas)}.** " + ", ".join(f"`{r}`" for r in rutas))
    lineas.extend([
        "", "## Validación humana", "",
        "Revisar la evidencia de instalación limpia y el carácter ficticio del corpus.",
        "La entrega acordada incluye un único video. La rúbrica escrita menciona",
        "una demo en vivo, por lo que el informe deja su evaluación pendiente.",
        "",
    ])
    return "\n".join(lineas), puntos, condiciones


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--con-docker", action="store_true")
    parser.add_argument("--con-frio", action="store_true",
                        help="Ejecuta la instalación limpia sobre el commit actual.")
    parser.add_argument("--informe", type=Path, default=RAIZ / "docs/gate3.md")
    args = parser.parse_args()
    informe, puntos, condiciones = construir_informe(
        reunir_evidencias(args.con_docker, args.con_frio)
    )
    args.informe.write_text(informe, encoding="utf-8")
    print(f"Informe: {args.informe}")
    return int(puntos < UMBRAL or any(estado != PASA for estado in condiciones))


if __name__ == "__main__":
    raise SystemExit(main())
