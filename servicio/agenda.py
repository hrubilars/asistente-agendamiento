"""Consulta los horarios del perfil activo en la agenda SQLite."""

from contextlib import closing
from sqlite3 import connect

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
