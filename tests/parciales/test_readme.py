"""Pruebas parciales de las reglas de instalación documentadas en el README."""

import verificar_readme as verificador


def test_readme_actual_cumple_las_ocho_reglas():
    """El documento del proyecto debe pasar el mismo chequeo de la entrega."""
    resultados = verificador.ejecutar_verificaciones()

    assert len(resultados) == 8
    assert all(correcta for _, _, (correcta, _) in resultados)


def test_detecta_una_seccion_requerida_ausente():
    """La guía debe alertar si desaparece una sección de revisión."""
    texto = "### Descripción\n### Requisitos\n"

    correcta, evidencia = verificador.revisar_secciones(texto)

    assert not correcta
    assert "Instalación" in evidencia


def test_detecta_que_falta_el_endpoint_de_salud():
    """La verificación de instalación debe incluir una comprobación real."""
    correcta, evidencia = verificador.revisar_verificacion('"estado":"ok"')

    assert not correcta
    assert "/api/salud" in evidencia


def test_detecta_una_variable_de_configuracion_ausente():
    """Las variables de ejemplo deben poder ubicarse en el README."""
    texto = "GEMINI_API_KEY PERFIL_PROFESIONAL"

    correcta, evidencia = verificador.revisar_configuracion(texto)

    assert not correcta
    assert "CLAVE_PROFESIONAL" in evidencia


def test_detecta_ruta_de_proyecto_ausente(tmp_path):
    """El README no debe describir carpetas que falten en el clon."""
    for ruta in ("servicio", "frontend", "docs/corpus", "tests"):
        (tmp_path / ruta).mkdir(parents=True, exist_ok=True)
    (tmp_path / "compose.yml").write_text("services: {}", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n", encoding="utf-8")

    texto = "servicio/ frontend/ docs/corpus/ tests/ compose.yml"
    correcta, evidencia = verificador.revisar_rutas_y_secretos(texto, tmp_path)

    assert correcta
    assert "estructura presente" in evidencia
