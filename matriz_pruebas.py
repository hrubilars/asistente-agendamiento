"""Define escenarios HTTP para las funciones principales del asistente.

Cada caso guarda la petición, el resultado esperado y el requisito que
comprueba. Los valores esperados salen de la ficha funcional y del
contrato de FastAPI. Los casos de seguimiento comparten un identificador
de sesión y deben ejecutarse en el orden en que aparecen.
"""

# Usamos la ruta de FastAPI porque la primera ejecución será en memoria.
# El prefijo /api se añade en Nginx al acceder desde la interfaz.
RUTA_CONSULTAS = "/consultas"
RUTA_DISPONIBILIDAD = "/disponibilidad"
RUTA_SOLICITUDES = "/solicitudes"

# El contrato admite hasta 500 caracteres. Con uno más comprobamos el
# rechazo justo fuera del límite, antes de entrar al flujo documental.
PREGUNTA_SOBRE_EL_LIMITE = "a" * 501

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "Consulta el precio de la clase individual",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {"pregunta": "¿Cuánto cuesta la clase individual?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["20.000"],
            "fuentes": ["docs/corpus/profesor/clase-individual.md"],
        },
        "cubre": ["RF-01"],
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
    {
        "id": "MP-05",
        "tipo": "valido",
        "escenario": "Consulta la disponibilidad de una clase",
        "peticion": {
            "metodo": "GET",
            "ruta": RUTA_DISPONIBILIDAD,
            "params": {
                "servicio": "Clase individual",
                "fecha": "2026-12-10",
            },
        },
        "esperado": {"estado": 200, "contiene": ["10:00:00"]},
        "cubre": ["RF-02", "CA-03"],
    },
    {
        "id": "MP-06",
        "tipo": "valido",
        "escenario": "Registra una solicitud pendiente con contacto ficticio",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_SOLICITUDES,
            "json": {
                "servicio": "Clase individual",
                "fecha": "2026-12-10",
                "hora": "10:00",
                "contacto": "matriz@example.invalid",
            },
        },
        "esperado": {"estado": 201, "contiene": ["pendiente"]},
        "cubre": ["RF-03", "CA-04"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "Intenta aprobar una solicitud sin la clave profesional",
        "peticion": {
            "metodo": "POST",
            "ruta": f"{RUTA_SOLICITUDES}/00000000000000000000000000000000/decision",
            "json": {"decision": "aprobar"},
        },
        # La API verifica la credencial antes de consultar o modificar el estado.
        "esperado": {"estado": 403, "contiene": ["No tienes permiso"]},
        "cubre": ["RF-04", "CA-07"],
    },
    {
        "id": "MP-08",
        "tipo": "valido",
        "escenario": "Consulta un servicio y establece el contexto de sesión",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {
                "pregunta": "¿Cuánto cuesta la clase individual?",
                "session_id": "matriz-seguimiento",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["20.000"],
            "fuentes": ["docs/corpus/profesor/clase-individual.md"],
        },
        "cubre": ["RF-05", "CA-08"],
    },
    {
        "id": "MP-09",
        "tipo": "valido",
        "escenario": "Resuelve una pregunta de seguimiento en la misma sesión",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {
                "pregunta": "¿Y cuánto dura ese servicio?",
                "session_id": "matriz-seguimiento",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["60 minutos"],
            "fuentes": ["docs/corpus/profesor/clase-individual.md"],
        },
        "cubre": ["RF-05", "CA-08"],
    },
    {
        "id": "MP-10",
        "tipo": "borde",
        "escenario": "Pide aclarar el servicio en una sesión sin contexto previo",
        "peticion": {
            "metodo": "POST",
            "ruta": RUTA_CONSULTAS,
            "json": {
                "pregunta": "¿Y cuánto dura ese servicio?",
                "session_id": "matriz-sesion-nueva",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["¿Por cuál servicio estás consultando?"],
            "fuentes": [],
        },
        "cubre": ["RF-05", "CA-08"],
    },
]
