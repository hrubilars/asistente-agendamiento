"""Detecta asignaciones de credenciales en documentación sin mostrar valores."""

import re


ASIGNACION = re.compile(
    r'''\b(GEMINI_API_KEY|CLAVE_PROFESIONAL)\s*=[ \t]*([^\s`]+)'''
)
EJEMPLOS = {"tu_clave_real", '""', "''"}


def detectar_secretos(texto):
    """Devuelve solo nombres de variables con valores que requieren revisión."""
    return sorted({
        nombre for nombre, valor in ASIGNACION.findall(texto)
        if valor not in EJEMPLOS and not valor.startswith(("$", "<"))
    })
