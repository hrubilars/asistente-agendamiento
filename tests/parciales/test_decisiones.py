"""Pruebas parciales de lectura y cruces de decisiones y limitaciones."""

import verificar_decisiones as verificador


def test_decisiones_del_proyecto_se_leen_con_sus_campos():
    """La ficha D-01 debe conservar su estado y su costo documentado."""
    decisiones = verificador.leer_decisiones()

    assert "D-01" in decisiones
    assert decisiones["D-01"]["Estado"] == "vigente"
    assert "LIM-05" in decisiones["D-01"]["Costo"]


def test_decision_sin_costo_no_pasa():
    """Una decisión sin explicar su consecuencia queda incompleta."""
    decisiones = {
        f"D-0{numero}": {
            "Estado": "vigente",
            "Contexto": "Contexto suficiente para esta prueba.",
            "Decisión": "Decisión suficiente para esta prueba.",
            "Alternativas descartadas": "Alternativas suficientemente descritas.",
            "Costo": "",
        }
        for numero in range(1, 6)
    }

    correcta, evidencia = verificador.decisiones_completas(decisiones)

    assert not correcta
    assert "Costo" in evidencia


def test_limitaciones_se_leen_de_la_tabla_de_seis_columnas():
    """El inventario debe recuperar el riesgo y origen de cada fila."""
    limitaciones = verificador.leer_limitaciones()

    assert "LIM-01" in limitaciones
    assert limitaciones["LIM-01"]["riesgo"] == "R7"
    assert "tests/test_modo_rag.py" in limitaciones["LIM-01"]["origen"]


def test_limitacion_declarada_en_la_matriz_debe_tener_fila():
    """La matriz no debe declarar una limitación ausente del inventario."""
    limitaciones = verificador.leer_limitaciones()
    limitaciones.pop("LIM-03")

    correcta, evidencia = verificador.limitaciones_completas(limitaciones)

    assert not correcta
    assert "LIM-03 está declarada y no está registrada" in evidencia


def test_riesgo_de_la_fila_debe_declarar_la_misma_limitacion():
    """No se puede asociar una limitación a un riesgo que no la cubre."""
    limitaciones = verificador.leer_limitaciones()
    limitaciones["LIM-01"]["riesgo"] = "R2"

    correcta, evidencia = verificador.limitaciones_utiles(limitaciones)

    assert not correcta
    assert "R2 no declara esta limitación" in evidencia


def test_readme_debe_citar_todas_las_decisiones_y_documentos():
    """La síntesis del README debe enlazar los registros completos."""
    decisiones = {"D-01": {}, "D-02": {}}
    texto = "D-01 existe. docs/decisiones.md y docs/limitaciones.md."

    correcta, evidencia = verificador.readme_cita(decisiones, texto)

    assert not correcta
    assert "el README no cita D-02" in evidencia


def test_origen_inexistente_no_se_acepta_como_evidencia():
    """Cada limitación debe apuntar a un archivo que exista."""
    limitaciones = {
        "LIM-99": {
            "origen": "docs/archivo-que-no-existe.md#hallazgo",
        }
    }

    correcta, evidencia = verificador.fuentes_existentes(limitaciones)

    assert not correcta
    assert "docs/archivo-que-no-existe.md" in evidencia
