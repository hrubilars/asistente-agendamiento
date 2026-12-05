"""Define los primeros casos de la matriz de pruebas del asistente.

Cada caso guarda la petición, el resultado esperado y el requisito que
comprueba. Los valores esperados salen de la ficha funcional y del
contrato de FastAPI.
"""

# Usamos la ruta de FastAPI porque la primera ejecución será en memoria.
# El prefijo /api se añade en Nginx al acceder desde la interfaz.
RUTA_CONSULTAS = "/consultas"

# El contrato admite hasta 500 caracteres. Con uno más comprobamos el
# rechazo justo fuera del límite, antes de entrar al flujo documental.
PREGUNTA_SOBRE_EL_LIMITE = "a" * 501

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "Consulta el precio del retrato profesional",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {"pregunta": "¿Cuánto cuesta el retrato profesional?"},
        },
        # CA-01 exige el precio y el documento que lo respalda.
        "esperado": {
            "estado": 200,
            "contiene": ["35.000"],
            "fuentes": ["docs/corpus/retrato-profesional.md"],
        },
        "cubre": ["RF-01", "CA-01"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "Envía una consulta sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {},
        },
        # Además del 422, comprobamos que la API identifique el campo.
        "esperado": {"estado": 422, "contiene": ["body.pregunta"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "Envía una pregunta de un carácter sobre el límite",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {"pregunta": PREGUNTA_SOBRE_EL_LIMITE},
        },
        "esperado": {"estado": 422, "contiene": ["body.pregunta", "500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "Pregunta por una dirección que no figura en el corpus",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {"pregunta": "¿Cuál es la dirección exacta del estudio?"},
        },
        # La pregunta es válida. El resultado esperado es una abstención
        # con HTTP 200 y sin citas, tal como establece CA-02.
        "esperado": {
            "estado": 200,
            "contiene": ["No tengo información suficiente"],
            "fuentes": [],
        },
        "cubre": ["RF-01", "CA-02"],
    },
]