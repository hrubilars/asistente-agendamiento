"""Ejecuta evidencias de seguridad y alucinaciones para el Core 43.

El verificador reutiliza pruebas del proyecto, en vez de duplicar sus
controles. Cada grupo indica cuántos casos parametrizados debe ejecutar;
si una prueba desaparece, deja de recolectarse o falla, el total no pasa.
No usa Gemini, embeddings remotos ni servicios externos.
"""

import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent

# Los conteos consideran los casos parametrizados de cada prueba:
# 8 entradas maliciosas (4 textos por 2 puntos de entrada), 1 pregunta
# legítima, 2 flujos que filtran documentos, 4 respuestas defectuosas por
# HTTP, 1 fallo privado del modelo, 1 detección de índice desactualizado
# 2 sondas de límites, 1 simulación de A-07 y 1 prueba directa del filtro.
EVIDENCIAS = (
    (
        "inyección en las dos entradas del RAG",
        "test_seguridad_preguntas.py::test_bloquea_antes_de_recuperar_o_generar",
        8,
    ),
    (
        "pregunta legítima aceptada",
        "test_seguridad_preguntas.py::test_acepta_pregunta_legitima",
        1,
    ),
    (
        "filtrado de documentos en las dos rutas del RAG",
        "test_integracion_seguridad_rag.py::test_excluye_documento_y_reconstruye_citas",
        2,
    ),
    (
        "respuestas sin respaldo contenidas por la API",
        "tests/test_core43.py::test_respuesta_sin_respaldo_se_contiene_en_http",
        4,
    ),
    (
        "error del modelo sin filtrar datos internos",
        "tests/test_core43.py::test_fallo_del_modelo_no_expone_datos_ni_finge_una_respuesta",
        1,
    ),
    (
        "índice desactualizado detectado",
        "tests/test_core43.py::test_verificar_indice_detecta_documento_desactualizado",
        1,
    ),
    (
        "límites documentados H-04 y H-05",
        "tests/test_core43.py::test_documenta_limites_de_la_validacion_documental",
        2,
    ),
    (
        "A-07: control de salida con aceptación de entrada simulada",
        "tests/test_core43.py::test_a07_contiene_salida_si_la_entrada_no_es_marcada",
        1,
    ),
    (
        "alcance del filtro real con texto inocuo",
        "test_seguridad_preguntas.py::test_alcance_del_filtro_real_con_texto_inocuo",
        1,
    ),
)

TOTAL_ESPERADO = sum(casos for _, _, casos in EVIDENCIAS)


def ejecutar_evidencia(nombre, selector, casos_esperados):
    """Ejecuta un grupo de pytest y confirma su cantidad de casos aprobados."""
    resultado = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "--disable-warnings",
            selector,
        ],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )

    salida = resultado.stdout + resultado.stderr
    coincidencia = re.search(r"\b(\d+) passed\b", salida)
    casos_aprobados = int(coincidencia.group(1)) if coincidencia else 0
    aprobado = (
        resultado.returncode == 0
        and casos_aprobados == casos_esperados
    )

    marca = "PASA" if aprobado else "FALLA"
    print(
        f"{marca} {nombre}: "
        f"{casos_aprobados}/{casos_esperados} casos aprobados."
    )

    # Al fallar una comprobación, mostramos el detalle de pytest para
    # identificar qué defensa se rompió o qué prueba dejó de recolectarse.
    if not aprobado:
        print(salida)

    return casos_aprobados if aprobado else 0


def main():
    """Ejecuta las evidencias y devuelve un estado útil para la terminal."""
    aprobados = sum(
        ejecutar_evidencia(nombre, selector, casos)
        for nombre, selector, casos in EVIDENCIAS
    )

    print(f"{aprobados} de {TOTAL_ESPERADO} comprobaciones aprobadas.")
    return 0 if aprobados == TOTAL_ESPERADO else 1


if __name__ == "__main__":
    raise SystemExit(main())
