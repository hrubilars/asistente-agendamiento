"""Comprueba la integridad de las solicitudes mediante HTTP y SQLite."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from sqlite3 import connect
from threading import Barrier

import pytest
from fastapi.testclient import TestClient

from servicio import agenda
from servicio.main import app


DATOS = {
    "servicio": "Clase individual",
    "fecha": "2026-12-10",
    "hora": "10:00",
    "contacto": "demo@example.invalid",
}
CLAVE = {"X-Clave-Profesional": "clave-ficticia-de-prueba"}


@pytest.fixture
def cliente(monkeypatch, tmp_path):
    """Cada escenario parte con un cupo libre en una base temporal."""
    monkeypatch.setattr(agenda, "RUTA_AGENDA", tmp_path / "agenda.sqlite3")
    monkeypatch.setattr(agenda, "cargar_datos_profesional", lambda: {
        "servicios": [{
            "nombre": DATOS["servicio"],
            "horarios_demo": [{"fecha": DATOS["fecha"], "hora": DATOS["hora"]}],
        }],
    })
    monkeypatch.setenv("CLAVE_PROFESIONAL", CLAVE["X-Clave-Profesional"])
    with TestClient(app) as cliente_pruebas:
        yield cliente_pruebas


def crear_solicitud(cliente):
    respuesta = cliente.post("/solicitudes", json=DATOS)
    assert respuesta.status_code == 201
    return respuesta.json()["id"]


def decidir(cliente, identificador, decision, encabezados):
    return cliente.post(
        f"/solicitudes/{identificador}/decision",
        json={"decision": decision},
        headers=encabezados,
    )


@pytest.mark.parametrize(
    "campo",
    ["servicio", "fecha", "hora", "contacto"],
)
def test_solicitud_rechaza_datos_obligatorios_sin_guardarla(cliente, campo):
    """CA-05: identifica el dato faltante y no crea una solicitud."""
    # Inicializamos la tabla de horarios antes de enviar la solicitud inválida.
    disponibilidad = cliente.get(
        "/disponibilidad",
        params={"servicio": DATOS["servicio"], "fecha": DATOS["fecha"]},
    )
    assert disponibilidad.status_code == 200

    datos = DATOS.copy()
    del datos[campo]

    respuesta = cliente.post("/solicitudes", json=datos)

    assert respuesta.status_code == 422
    assert f"body.{campo}" in {
        detalle["campo"] for detalle in respuesta.json()["campos"]
    }

    # Consultar un identificador inexistente crea la tabla de solicitudes
    # para poder comprobar que la entrada inválida no guardó ningún registro.
    consulta = cliente.get("/solicitudes/solicitud-inexistente")
    assert consulta.status_code == 404

    with closing(connect(agenda.RUTA_AGENDA)) as conexion:
        cantidad = conexion.execute(
            "SELECT COUNT(*) FROM solicitudes"
        ).fetchone()[0]

    assert cantidad == 0


def comprobar_reserva(cliente, reservada):
    """Contrasta el estado guardado con la disponibilidad que ve el cliente."""
    with closing(connect(agenda.RUTA_AGENDA)) as conexion:
        confirmadas = conexion.execute(
            "SELECT COUNT(*) FROM solicitudes WHERE estado = 'confirmada'"
        ).fetchone()[0]
        ocupado = conexion.execute("SELECT reservado FROM horarios").fetchone()[0]

    assert confirmadas == ocupado == int(reservada)
    respuesta = cliente.get("/disponibilidad", params={
        "servicio": DATOS["servicio"], "fecha": DATOS["fecha"],
    })
    assert respuesta.status_code == 200
    assert respuesta.json()["horarios"] == ([] if reservada else ["10:00:00"])


@pytest.mark.parametrize(
    ("decisiones", "estados", "codigos"),
    [
        ([], ("pendiente", "pendiente"), []),
        ([(0, "aprobar", {})], ("pendiente", "pendiente"), [403]),
        ([(0, "aprobar", {"X-Clave-Profesional": "incorrecta"})],
         ("pendiente", "pendiente"), [403]),
        ([(0, "aprobar", CLAVE)], ("confirmada", "pendiente"), [200]),
        ([(0, "rechazar", CLAVE)], ("rechazada", "pendiente"), [200]),
        ([(0, "aprobar", CLAVE), (0, "aprobar", CLAVE)],
         ("confirmada", "pendiente"), [200, 200]),
        ([(0, "aprobar", CLAVE), (1, "aprobar", CLAVE)],
         ("confirmada", "pendiente"), [200, 409]),
        ([(0, "rechazar", CLAVE), (0, "aprobar", CLAVE)],
         ("rechazada", "pendiente"), [200, 409]),
        ([(0, "aprobar", CLAVE), (0, "rechazar", CLAVE)],
         ("confirmada", "pendiente"), [200, 409]),
    ],
    ids=[
        "dos-pendientes", "sin-clave", "clave-incorrecta", "aprobar",
        "rechazar", "aprobacion-repetida", "cupo-ya-confirmado",
        "aprobar-rechazada", "rechazar-confirmada",
    ],
)
def test_decisiones_de_agenda(cliente, decisiones, estados, codigos):
    solicitudes = [crear_solicitud(cliente), crear_solicitud(cliente)]

    for (indice, decision, encabezados), codigo in zip(decisiones, codigos):
        respuesta = decidir(cliente, solicitudes[indice], decision, encabezados)
        assert respuesta.status_code == codigo

    for identificador, estado in zip(solicitudes, estados):
        respuesta = cliente.get(f"/solicitudes/{identificador}")
        assert respuesta.status_code == 200
        assert respuesta.json()["estado"] == estado

    comprobar_reserva(cliente, "confirmada" in estados)


def test_aprobaciones_concurrentes_para_el_mismo_cupo(cliente):
    solicitudes = [crear_solicitud(cliente), crear_solicitud(cliente)]
    inicio = Barrier(2, timeout=5)

    def aprobar(identificador):
        # Los dos hilos salen juntos y la API abre una conexión por decisión.
        inicio.wait()
        return decidir(cliente, identificador, "aprobar", CLAVE).status_code

    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        codigos = list(ejecutor.map(aprobar, solicitudes))

    assert sorted(codigos) == [200, 409]
    for identificador, codigo in zip(solicitudes, codigos):
        respuesta = cliente.get(f"/solicitudes/{identificador}")
        assert respuesta.status_code == 200
        assert respuesta.json()["estado"] == (
            "confirmada" if codigo == 200 else "pendiente"
        )

    comprobar_reserva(cliente, True)


def test_chat_consulta_disponibilidad_en_lenguaje_natural(cliente, monkeypatch):
    from datetime import datetime

    from servicio import logica

    class RelojDemo:
        @staticmethod
        def now(zona):
            return datetime(2026, 12, 16, tzinfo=zona)

    monkeypatch.setattr(logica, "datetime", RelojDemo)
    monkeypatch.setattr(logica, "cargar_datos_profesional", agenda.cargar_datos_profesional)

    def consultar(pregunta):
        respuesta = cliente.post("/consultas", json={"pregunta": pregunta})
        assert respuesta.status_code == 200
        assert respuesta.json()["fuentes"] == []
        return respuesta.json()["respuesta"]

    explicita = consultar("Disponibilidad: Clase individual | 2026-12-10")
    assert "10:00" in explicita
    assert consultar("¿Hay disponibilidad para clases individuales el 10 de diciembre?") == explicita
    assert consultar("¿Hay cupos para clase individual el 2026-12-10?") == explicita
    assert consultar("¿Hay disponibilidad para clase individual el 10 de diciembre de 2026?") == explicita
    assert "¿Para qué fecha" in consultar("¿Hay cupos para clase individual?")
    assert "no es válida" in consultar("¿Hay cupos para clase individual el 31 de febrero?")
    assert "¿Por cuál servicio" in consultar("¿Hay cupos el 10 de diciembre?")
    assert "No hay horarios" in consultar("¿Hay cupos para clase individual el 11 de diciembre?")

    identificador = crear_solicitud(cliente)
    assert decidir(cliente, identificador, "aprobar", CLAVE).status_code == 200
    assert "No hay horarios" in consultar("¿Hay cupos para clase individual el 10 de diciembre?")


def test_chat_solicita_hora_en_una_frase(cliente, monkeypatch):
    from servicio import logica

    monkeypatch.setattr(logica, "cargar_datos_profesional", agenda.cargar_datos_profesional)

    def enviar(pregunta):
        respuesta = cliente.post("/consultas", json={"pregunta": pregunta})
        assert respuesta.status_code == 200
        assert respuesta.json()["fuentes"] == []
        return respuesta.json()["respuesta"]

    def contactos_guardados():
        cliente.get("/solicitudes/no-existe")
        with closing(connect(agenda.RUTA_AGENDA)) as conexion:
            return conexion.execute("SELECT contacto FROM solicitudes").fetchall()

    pedido = "Quiero solicitar una hora para la clase individual el 10 de diciembre de 2026 a las 10:00"
    assert "en un solo mensaje" in enviar(pedido)
    assert "10:00" in enviar("¿Hay disponibilidad para clase individual el 10 de diciembre de 2026?")
    assert contactos_guardados() == []

    respuesta = enviar(f"{pedido}. Mi correo es Demo+gate@example.invalid.")
    assert "pendiente de confirmación" in respuesta
    identificador = respuesta.split()[1]
    assert contactos_guardados() == [("Demo+gate@example.invalid",)]
    assert cliente.get(f"/solicitudes/{identificador}").json()["estado"] == "pendiente"
    assert "pendiente de confirmación" in enviar(
        "Solicitar hora: Clase individual | 2026-12-10 | 10:00 | demo@example.invalid"
    )
    assert decidir(cliente, identificador, "aprobar", CLAVE).status_code == 200
    assert "no está disponible" in enviar(f"{pedido}. Mi correo es tercero@example.invalid.")
    assert len(contactos_guardados()) == 2
