"""Genera una referencia Markdown con ejemplos observados de la API."""

import json
import os
import secrets
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
DESTINO = RAIZ / "docs" / "api.md"


def json_bloque(contenido):
    """Presenta una respuesta JSON sin modificar sus campos."""
    return json.dumps(contenido, ensure_ascii=False, indent=2)


def comprobar(respuesta, estado, campos=None):
    """Detiene la generación si la API no entrega lo esperado."""
    # No documentamos una respuesta que contradiga el contrato HTTP de la ruta.
    if respuesta.status_code != estado:
        raise RuntimeError(
            f"La API respondió HTTP {respuesta.status_code}; se esperaba {estado}."
        )

    # Revisamos los campos que importan al ejemplo y permitimos otros campos
    # adicionales que la API pueda incorporar al modelo de respuesta.
    cuerpo = respuesta.json()
    for campo, valor in (campos or {}).items():
        if cuerpo.get(campo) != valor:
            raise RuntimeError(f"La respuesta no cumple el campo {campo!r}.")
    return cuerpo


def generar_documento():
    """Ejecuta ejemplos seguros y devuelve la referencia de API observada."""
    # El valor solo autoriza las llamadas de esta ejecución local. Nunca se
    # incluye en el documento ni se escribe en la configuración del usuario.
    clave_prueba = secrets.token_hex(32)
    os.environ["CLAVE_PROFESIONAL"] = clave_prueba

    # Este cliente selecciona el perfil profesor, el RAG simulado y bases
    # temporales para la agenda y sus registros.
    from ejecutar_matriz import cliente_simulado

    with cliente_simulado() as cliente:
        # Conservamos las respuestas reales del cliente de pruebas para
        # escribir en el documento lo que devolvió esta versión de la API.
        salud = comprobar(
            cliente.get("/salud"), 200,
            {"estado": "ok", "modo_rag": "simulado"},
        )
        consulta = comprobar(
            cliente.post("/consultas", json={
                "pregunta": "¿Cuánto cuesta la clase individual?",
                "session_id": "referencia-api",
            }), 200,
        )
        disponibilidad = comprobar(
            cliente.get("/disponibilidad", params={
                "servicio": "Clase individual", "fecha": "2026-12-10",
            }), 200,
        )

        datos_solicitud = {
            "servicio": "Clase individual",
            "fecha": "2026-12-10",
            "hora": "10:00",
            "contacto": "ejemplo@example.invalid",
        }
        solicitud = comprobar(
            cliente.post("/solicitudes", json=datos_solicitud),
            201, {"estado": "pendiente"},
        )
        ruta_estado = f"/solicitudes/{solicitud['id']}"
        pendiente = comprobar(
            cliente.get(ruta_estado), 200, {"estado": "pendiente"},
        )

        # La misma solicitud permite demostrar que una decisión sin clave
        # no se aplica y que la clave autorizada confirma el horario.
        decision = {"decision": "aprobar"}
        no_autorizada = comprobar(
            cliente.post(f"{ruta_estado}/decision", json=decision),
            403, {"codigo": 403},
        )
        confirmada = comprobar(
            cliente.post(
                f"{ruta_estado}/decision", json=decision,
                headers={"X-Clave-Profesional": clave_prueba},
            ), 200, {"estado": "confirmada"},
        )
        sin_cupo = comprobar(
            cliente.get("/disponibilidad", params={
                "servicio": "Clase individual", "fecha": "2026-12-10",
            }), 200, {"horarios": []},
        )
        ocupado = comprobar(
            cliente.post("/solicitudes", json=datos_solicitud),
            409, {"codigo": 409},
        )
        invalida = comprobar(
            cliente.post("/consultas", json={"pregunta": " "}),
            422, {"codigo": 422},
        )
        inexistente = comprobar(
            cliente.get("/solicitudes/00000000000000000000000000000000"),
            404, {"codigo": 404},
        )

    # La API genera un ID diferente en cada ejecución. Lo excluimos para que
    # el Markdown no cambie por un identificador aleatorio.
    ejemplos = [
        ("GET /salud · HTTP 200", salud),
        ("POST /consultas · HTTP 200", consulta),
        ("GET /disponibilidad · HTTP 200", disponibilidad),
        ("POST /solicitudes · HTTP 201", {
            k: v for k, v in solicitud.items() if k != "id"
        }),
        ("GET /solicitudes/{identificador} — pendiente · HTTP 200", {
            k: v for k, v in pendiente.items() if k != "id"
        }),
        ("POST /solicitudes/{identificador}/decision — sin clave · HTTP 403", no_autorizada),
        ("POST /solicitudes/{identificador}/decision — autorizado · HTTP 200", {
            k: v for k, v in confirmada.items() if k != "id"
        }),
        ("GET /disponibilidad — cupo confirmado · HTTP 200", sin_cupo),
        ("POST /solicitudes — horario ocupado · HTTP 409", ocupado),
        ("POST /consultas — entrada inválida · HTTP 422", invalida),
        ("GET /solicitudes/{identificador} — inexistente · HTTP 404", inexistente),
    ]

    lineas = [
        "# Referencia de la API HTTP", "",
        "Ejemplos obtenidos al ejecutar la API FastAPI con el perfil profesor,",
        "RAG simulado y una agenda SQLite temporal. El contacto es ficticio.",
        "El identificador de la solicitud se omite para mantener el ejemplo",
        "estable entre ejecuciones.", "",
        "Base local detrás de Nginx: `http://localhost:8088/api`.", "",
        "La clave del profesional se configura fuera del repositorio. No se",
        "incluye el valor usado para generar este documento.", "",
        "## Ejemplos de solicitudes", "",
        "Consulta documental, con identificador opcional de sesión:", "",
        "```json",
        json_bloque({
            "pregunta": "¿Cuánto cuesta la clase individual?",
            "session_id": "mi-conversacion",
        }),
        "```", "",
        "Disponibilidad: `GET /disponibilidad?servicio=Clase%20individual&fecha=2026-12-10`.", "",
        "Crear solicitud; el contacto debe ser ficticio en pruebas:", "",
        "```json",
        json_bloque({
            "servicio": "Clase individual",
            "fecha": "2026-12-10",
            "hora": "10:00",
            "contacto": "ejemplo@example.invalid",
        }),
        "```", "",
        "Decisión del profesional, enviada con el encabezado",
        "`X-Clave-Profesional` configurado en el entorno:", "",
        "```json", json_bloque({"decision": "aprobar"}), "```", "",
    ]
    # Todas las respuestas se muestran como JSON para poder copiarlas al
    # cliente HTTP o compararlas con la documentación interactiva.
    for titulo, cuerpo in ejemplos:
        lineas.extend([
            f"## {titulo}", "", "```json", json_bloque(cuerpo), "```", "",
        ])

    lineas.extend([
        "## Reglas de entrada", "",
        "- `pregunta`: entre 3 y 500 caracteres después de quitar espacios externos.",
        "- `session_id`: opcional, entre 1 y 128 caracteres.",
        "- `servicio`: entre 1 y 128 caracteres; `fecha` usa `AAAA-MM-DD`.",
        "- La hora se envía en formato `HH:MM`, sin zona horaria.",
        "- `decision` acepta `aprobar` o `rechazar`.",
        "- El endpoint de decisión requiere `X-Clave-Profesional`.", "",
        "Detrás de Nginx, Swagger y OpenAPI están en `/api/docs` y `/api/openapi.json`.",
        "Al ejecutar FastAPI directamente, están en `/docs` y `/openapi.json`.", "",
    ])
    return "\n".join(lineas)


def main():
    """Guarda la referencia solo si todos los ejemplos dieron el estado esperado."""
    contenido = generar_documento()
    DESTINO.write_text(contenido, encoding="utf-8")
    print(f"Referencia generada: {DESTINO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
