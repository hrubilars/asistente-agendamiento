"""Casos compartidos para probar la API desde dentro y desde fuera."""


CASOS = [
    # CASOS VÁLIDOS:
    # Comprobamos salud, respuesta respaldada y abstención.
    {
        "id": "V-01",
        "descripcion": "El servicio responde a la comprobación de salud.",
        "metodo": "GET",
        "ruta": "/salud",
        "estado": 200,
        "contiene": '"estado":"ok"',
    },
    {
        "id": "V-02",
        "descripcion": "La consulta devuelve una fuente del servicio solicitado.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "pregunta": "¿Cuánto cuesta la sesión familiar y cuánto dura?"
        },
        "estado": 200,
        # Comprobamos una fuente estable, porque la redacción
        # de la respuesta generada puede variar entre consultas.
        "contiene": "docs/corpus/sesion-familiar.md",
    },
    {
        "id": "V-03",
        "descripcion": "Una consulta sin cobertura devuelve fuentes vacías.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {
            "pregunta": "¿Cuál es la dirección exacta del estudio?"
        },
        "estado": 200,
        # No tener información es una respuesta válida del asistente,
        # por eso esperamos 200 y no un error 404.
        "contiene": '"fuentes":[]',
    },

    # CASOS INVÁLIDOS:
    # Estas entradas deben rechazarse antes de ejecutar el RAG.
    {
        "id": "I-01",
        "descripcion": "Falta el campo obligatorio pregunta.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-02",
        "descripcion": "La pregunta está vacía.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": ""},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-03",
        "descripcion": "La pregunta contiene únicamente espacios.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-04",
        "descripcion": "La pregunta no alcanza los tres caracteres.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "ab"},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-05",
        "descripcion": "La pregunta supera los 500 caracteres.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "a" * 501},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-06",
        "descripcion": "La pregunta es un número en lugar de texto.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": 123},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-07",
        "descripcion": "La pregunta tiene un valor nulo.",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": None},
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-08",
        "descripcion": "El cuerpo contiene un JSON incompleto.",
        "metodo": "POST",
        "ruta": "/consultas",
        # Enviamos texto sin procesar para comprobar un JSON roto.
        "contenido": '{"pregunta":',
        "estado": 422,
        "contiene": '"codigo":422',
    },
    {
        "id": "I-09",
        "descripcion": "Se utiliza GET en una ruta que requiere POST.",
        "metodo": "GET",
        "ruta": "/consultas",
        "estado": 405,
        "contiene": '"codigo":405',
    },
    {
        "id": "I-10",
        "descripcion": "Se solicita una ruta inexistente.",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": '"codigo":404',
    },
]


def ejecutar_caso(cliente, caso):
    """Envía un caso y devuelve cumplimiento, estado y cuerpo."""

    # Ambos clientes ofrecen .request(): el TestClient de pytest
    # y el cliente HTTP externo. Así compartimos la misma tabla.
    if "contenido" in caso:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        respuesta = cliente.request(
            caso["metodo"],
            caso["ruta"],
            json=caso.get("json"),
        )

    # Un caso pasa únicamente si coincide tanto el estado HTTP
    # como el fragmento esperado en el cuerpo de la respuesta.
    correcto = (
        respuesta.status_code == caso["estado"]
        and caso["contiene"] in respuesta.text
    )

    return correcto, respuesta.status_code, respuesta.text