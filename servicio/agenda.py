"""Consulta los horarios del perfil activo en la agenda SQLite."""

import logging
from contextlib import closing
from sqlite3 import Row, connect
from uuid import uuid4

from logging_rag import contexto_consulta, registrar_evento
from seguridad_rag import normalizar_para_revision
from src.consumir_gemini import cargar_datos_profesional
from src.perfil import PERFIL, RAIZ


RUTA_AGENDA = RAIZ / ".local" / f"agenda-{PERFIL}.sqlite3"


def horarios_disponibles(servicio, fecha):
    """Devuelve el nombre del servicio y sus horarios libres para la fecha."""
    nombre = normalizar_para_revision(servicio)
    datos = next(
        (
            elemento for elemento in cargar_datos_profesional()["servicios"]
            if normalizar_para_revision(elemento["nombre"]) == nombre
        ),
        None,
    )
    if datos is None:
        return None

    RUTA_AGENDA.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(RUTA_AGENDA)) as conexion, conexion:
        conexion.execute("""
            CREATE TABLE IF NOT EXISTS horarios (
                servicio TEXT NOT NULL,
                fecha TEXT NOT NULL,
                hora TEXT NOT NULL,
                reservado INTEGER NOT NULL DEFAULT 0 CHECK (reservado IN (0, 1)),
                PRIMARY KEY (servicio, fecha, hora)
            )
        """)
        # Al volver a cargar los horarios de la demo, conservamos el estado
        # registrado en SQLite para cada cupo.
        conexion.executemany(
            "INSERT OR IGNORE INTO horarios (servicio, fecha, hora) VALUES (?, ?, ?)",
            [
                (datos["nombre"], horario["fecha"], horario["hora"])
                for horario in datos.get("horarios_demo", [])
            ],
        )
        filas = conexion.execute(
            """
            SELECT hora FROM horarios
            WHERE servicio = ? AND fecha = ? AND reservado = 0
            ORDER BY hora
            """,
            (datos["nombre"], fecha.isoformat()),
        ).fetchall()

    return datos["nombre"], [fila[0] for fila in filas]


def preparar_solicitudes(conexion):
    """Añade la tabla a la agenda existente cuando se necesita."""
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS solicitudes (
            id TEXT PRIMARY KEY,
            servicio TEXT NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            contacto TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'pendiente'
        )
    """)


def crear_solicitud(solicitud):
    """Registra el inicio y resultado del alta de una solicitud."""
    with contexto_consulta():
        registrar_evento("solicitud_iniciada")
        try:
            resultado = _guardar_solicitud(solicitud)
        except Exception as error:
            # El mensaje de la excepción podría contener datos de la petición.
            registrar_evento(
                "solicitud_fallida", nivel=logging.ERROR,
                tipo_error=type(error).__name__,
            )
            raise

        if resultado is None:
            registrar_evento("solicitud_fallida", motivo="horario_no_disponible")
        else:
            registrar_evento("solicitud_finalizada", estado=resultado["estado"])
        return resultado


def _guardar_solicitud(solicitud):
    """Guarda la solicitud pendiente sin reservar el cupo."""
    disponible = horarios_disponibles(solicitud.servicio, solicitud.fecha)
    if disponible is None:
        return None

    identificador = uuid4().hex
    fecha = solicitud.fecha.isoformat()
    hora = solicitud.hora.isoformat(timespec="minutes")
    with closing(connect(RUTA_AGENDA)) as conexion, conexion:
        preparar_solicitudes(conexion)
        # Comprobamos el cupo al escribir porque pudo confirmarse
        # después de la consulta de disponibilidad.
        insercion = conexion.execute(
            """
            INSERT INTO solicitudes (id, servicio, fecha, hora, contacto)
            SELECT ?, servicio, fecha, hora, ? FROM horarios
            WHERE servicio = ? AND fecha = ? AND hora = ? AND reservado = 0
            """,
            (identificador, solicitud.contacto, disponible[0], fecha, hora),
        )
        if insercion.rowcount == 0:
            return None

    return consultar_solicitud(identificador)


def consultar_solicitud(identificador):
    """Recupera el estado público sin exponer el contacto."""
    if not RUTA_AGENDA.is_file():
        return None

    with closing(connect(RUTA_AGENDA)) as conexion, conexion:
        preparar_solicitudes(conexion)
        conexion.row_factory = Row
        fila = conexion.execute(
            "SELECT id, servicio, fecha, hora, estado FROM solicitudes WHERE id = ?",
            (identificador,),
        ).fetchone()

    return dict(fila) if fila is not None else None


def decidir_solicitud(identificador, decision):
    """Aplica una decisión y devuelve el estado y el código HTTP."""
    if not RUTA_AGENDA.is_file():
        return None, 404

    with closing(connect(RUTA_AGENDA)) as conexion, conexion:
        # Tomamos el bloqueo de escritura antes de leer la solicitud.
        # Así dos aprobaciones no pueden confirmar el mismo cupo.
        conexion.execute("BEGIN IMMEDIATE")
        preparar_solicitudes(conexion)
        fila = conexion.execute(
            "SELECT servicio, fecha, hora, estado FROM solicitudes WHERE id = ?",
            (identificador,),
        ).fetchone()
        if fila is None:
            return None, 404

        servicio, fecha, hora, estado = fila
        estado_final = "confirmada" if decision == "aprobar" else "rechazada"
        # Una repetición de la misma decisión devuelve el estado ya guardado.
        if estado != estado_final:
            if estado != "pendiente":
                return None, 409
            if decision == "aprobar":
                cambio = conexion.execute(
                    """
                    UPDATE horarios SET reservado = 1
                    WHERE servicio = ? AND fecha = ? AND hora = ? AND reservado = 0
                    """,
                    (servicio, fecha, hora),
                )
                if cambio.rowcount != 1:
                    return None, 409

            # El cambio de cupo y el nuevo estado se guardan juntos.
            conexion.execute(
                "UPDATE solicitudes SET estado = ? WHERE id = ?",
                (estado_final, identificador),
            )

    return consultar_solicitud(identificador), 200
