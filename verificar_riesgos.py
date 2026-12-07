"""Comprueba la vigencia de la matriz y ejecuta la evidencia del Bloque 43."""

import subprocess
import sys

from matriz_riesgos import ARCHIVO, RAIZ, RIESGOS, generar_documento


def main():
    """Devuelve un código de error si la matriz o alguna prueba falla."""
    try:
        documento = generar_documento(RIESGOS)
        vigente = ARCHIVO.read_text(encoding="utf-8") == documento
    except (OSError, ValueError) as error:
        print(f"FALLA matriz: {error}")
        return 1

    if not vigente:
        print("FALLA matriz: ejecuta python matriz_riesgos.py para actualizarla.")
        return 1

    print("PASA matriz: estructura válida y documento vigente.")
    resultados = {}
    aprobados = 0
    for riesgo in RIESGOS:
        pruebas = riesgo["pruebas"]
        # Algunos controles tienen una prueba en común. Conservamos su
        # resultado para evitar ejecutar dos veces la misma evidencia.
        if pruebas not in resultados:
            resultados[pruebas] = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--disable-warnings", *pruebas],
                cwd=RAIZ,
                capture_output=True,
                text=True,
            )

        resultado = resultados[pruebas]
        aprobado = resultado.returncode == 0
        aprobados += aprobado
        marca = "PASA" if aprobado else "FALLA"
        print(f"{marca} {riesgo['id']}: evidencia ejecutable.")
        if not aprobado:
            print(resultado.stdout)
            print(resultado.stderr, file=sys.stderr)

    print(f"{aprobados} de {len(RIESGOS)} riesgos con evidencia aprobada.")
    return int(aprobados != len(RIESGOS))


if __name__ == "__main__":
    raise SystemExit(main())
