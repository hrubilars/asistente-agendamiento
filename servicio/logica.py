"""Conecta la API con el RAG real o con componentes de prueba."""

import os
import re
from collections import OrderedDict
from datetime import date, datetime
from zoneinfo import ZoneInfo
from threading import Lock

from chromadb.errors import NotFoundError
from dotenv import load_dotenv
from pydantic import ValidationError
from langchain_google_genai import ChatGoogleGenerativeAI

from cadena_asistente import MODELO
from indexar_corpus import INDICE, RAIZ
from logging_rag import configurar_logger
from recuperar_corpus import abrir_indice
from registro_rag import registrar_consulta
from seguridad_rag import normalizar_para_revision, validar_pregunta_segura
from servicio.errores import RAGNoDisponible
from servicio.herramientas_agenda import crear_herramientas_agenda
from src.consumir_gemini import cargar_datos_profesional


# Estos recursos se preparan una sola vez por proceso.
_recursos = None
_modo_recursos = None
_bloqueo_inicializacion = Lock()
_bloqueo_registro = Lock()
_registro_preparado = False


def preparar_registro():
    """Configura el registro del servicio sin abrir Chroma ni Gemini."""
    global _registro_preparado

    with _bloqueo_registro:
        if not _registro_preparado:
            configurar_logger(archivo=RAIZ / "logs" / "rag.jsonl")
            _registro_preparado = True


def modo_rag():
    """Lee una configuración explícita; nunca elige un respaldo por error."""
    modo = os.getenv("RAG_MODO", "real").strip().lower()

    if modo not in {"real", "simulado"}:
        raise RuntimeError("RAG_MODO debe ser real o simulado.")

    return modo


def obtener_recursos():
    """Prepara los componentes correspondientes al modo seleccionado."""
    global _recursos, _modo_recursos

    modo = modo_rag()

    with _bloqueo_inicializacion:
        if _recursos is not None:
            # Evita mezclar recursos si alguien cambia el modo
            # dentro de un proceso que ya estaba funcionando.
            if _modo_recursos != modo:
                raise RuntimeError(
                    "Reinicia el servicio para cambiar el modo del RAG."
                )
            return _recursos

        if modo == "simulado":
            # Estos componentes no abren Chroma ni llaman a Gemini.
            from servicio.simulacion import AlmacenSimulado, ModeloSimulado

            almacen = AlmacenSimulado()
            modelo = ModeloSimulado()

        else:
            # El modo real conserva los requisitos anteriores.
            # Si falta algo, falla: no cambia silenciosamente a simulación.
            load_dotenv(RAIZ / ".env")
            clave = os.getenv("GEMINI_API_KEY")

            if not clave:
                raise RAGNoDisponible("Falta configurar GEMINI_API_KEY.")

            mensaje_indice = "El índice no está disponible. Ejecuta primero indexar_corpus.py indexar."
            if not (INDICE / "chroma.sqlite3").is_file():
                raise RAGNoDisponible(mensaje_indice)

            try:
                almacen = abrir_indice(clave)
            except NotFoundError as error:
                # Una base existente también puede carecer de la colección del perfil.
                raise RAGNoDisponible(mensaje_indice) from error
            modelo = ChatGoogleGenerativeAI(
                model=MODELO,
                api_key=clave,
                vertexai=False,
                timeout=90,
                max_retries=0,
            )

        # Ambos modos recorren el logging real.
        preparar_registro()

        # Solo conservamos los recursos si toda la preparación terminó.
        _recursos = (almacen, modelo)
        _modo_recursos = modo
        return _recursos


# Para el seguimiento documental basta recordar el servicio mencionado.
# Los precios y duraciones siempre se vuelven a consultar en el corpus.
_servicios_por_sesion = OrderedDict()
_bloqueo_sesiones = Lock()
_MAX_SESIONES = 256


def pregunta_con_contexto(pregunta, session_id):
    """Completa una pregunta de seguimiento con el servicio de esa sesión."""
    consulta = normalizar_para_revision(pregunta)
    nombres = [
        servicio["nombre"] for servicio in cargar_datos_profesional()["servicios"]
        if re.search(r"\b" + re.escape(normalizar_para_revision(servicio["nombre"])) + r"\b", consulta)
    ]

    with _bloqueo_sesiones:
        if nombres:
            # Si el cliente compara dos servicios, el siguiente «ese servicio»
            # es ambiguo. Quitamos el referente anterior para pedir aclaración.
            _servicios_por_sesion.pop(session_id, None)
            if len(nombres) == 1:
                _servicios_por_sesion[session_id] = nombres[0]
                if len(_servicios_por_sesion) > _MAX_SESIONES:
                    _servicios_por_sesion.popitem(last=False)
            return pregunta

        # Una pregunta con tema propio se envía tal como llegó. Únicamente
        # añadimos contexto si hay una referencia o una pregunta breve implícita.
        seguimiento = re.search(r"\b(?:ese|este|dicho) servicio\b", consulta)
        breve = consulta.strip("¿?¡!. ")
        if not seguimiento and not re.fullmatch(
            r"(?:y[ ¿]+)?(?:cuanto dura|cuanto cuesta|que precio tiene)", breve
        ):
            return pregunta

        servicio = _servicios_por_sesion.get(session_id)
        if servicio is None:
            return None

        _servicios_por_sesion.move_to_end(session_id)
        return f"{pregunta} (Servicio consultado: {servicio})."


MESES_AGENDA = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)
INTENCION_DISPONIBILIDAD = re.compile(
    r"\b(?:(?:hay|tienes?|tienen|queda[n]?|ver|consultar|revisar|"
    r"quisiera saber la|quiero saber la)\s+(?:la\s+)?"
    r"(?:disponibilidad|cupos?|horarios?|horas?\s+libres?)"
    r"|(?:que|cuales son los)\s+(?:cupos|horarios)\s+(?:hay|tienes|estan disponibles))\b"
)
FECHA_ISO_AGENDA = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
FECHA_ESCRITA_AGENDA = re.compile(
    r"\b(?P<dia>\d{1,2}) de (?P<mes>" + "|".join(MESES_AGENDA)
    + r")(?: del? (?P<anio>\d{4}))?\b"
)


INTENCION_SOLICITUD = re.compile(
    r"^(?:quiero|quisiera) (?:solicitar|pedir|agendar|reservar)\b"
)
HORA_AGENDA = re.compile(r"(?<![\d:])(?:[01]?\d|2[0-3]):[0-5]\d(?![\d:])")
CORREO_AGENDA = re.compile(
    r"\b[A-Z0-9_+%-]+(?:\.[A-Z0-9_+%-]+)*@"
    r"[A-Z0-9-]+(?:\.[A-Z0-9-]+)*\.[A-Z]{2,}\b",
    re.IGNORECASE,
)


def interpretar_agenda(pregunta):
    """Reconoce consultas de cupos y peticiones directas de solicitud."""
    texto = normalizar_para_revision(pregunta)
    solicitar = INTENCION_SOLICITUD.match(texto) and not re.search(r"[¿?]", texto)
    if not solicitar and not INTENCION_DISPONIBILIDAD.search(texto):
        return None

    operacion = "solicitar hora" if solicitar else "disponibilidad"
    mensaje_solicitud = (
        "Envía en un solo mensaje el servicio, la fecha, la hora y el correo. "
        "Por ejemplo: Quiero solicitar una hora para la clase individual "
        "el 10 de diciembre de 2026 a las 10:00. Mi correo es demo@example.invalid."
    )
    if solicitar:
        horas = HORA_AGENDA.findall(texto)
        correos = CORREO_AGENDA.findall(pregunta)
        if len(horas) != 1 or len(correos) != 1:
            return mensaje_solicitud

    servicios = []
    for entrada in cargar_datos_profesional()["servicios"]:
        nombre = entrada["nombre"]
        palabras = normalizar_para_revision(nombre).split()
        patron = r"\b" + r"\s+".join(
            re.escape(palabra) + r"(?:es|s)?"
            for palabra in palabras
        ) + r"\b"
        if re.search(patron, texto):
            servicios.append(nombre)

    if len(servicios) != 1:
        if solicitar:
            return mensaje_solicitud
        return "¿Por cuál servicio quieres consultar disponibilidad?"

    fechas = list(FECHA_ISO_AGENDA.finditer(texto))
    fechas.extend(FECHA_ESCRITA_AGENDA.finditer(texto))
    if len(fechas) != 1:
        if solicitar:
            return mensaje_solicitud
        return "¿Para qué fecha quieres consultar? Indica una sola, por ejemplo 10 de diciembre de 2026."

    fecha = fechas[0]
    try:
        if fecha.re is FECHA_ISO_AGENDA:
            dia_consulta = date.fromisoformat(fecha.group())
        else:
            anio = fecha.group("anio")
            if anio is None:
                anio = datetime.now(ZoneInfo("America/Santiago")).year
            mes = MESES_AGENDA.index(fecha.group("mes")) + 1
            dia_consulta = date(int(anio), mes, int(fecha.group("dia")))
    except ValueError:
        return "Esa fecha no es válida. Indícame una fecha, por ejemplo 10 de diciembre de 2026."

    campos = (servicios[0], dia_consulta.isoformat())
    if solicitar:
        campos += (horas[0], correos[0])
    return operacion, campos


def responder_agenda(pregunta):
    """Consulta cupos y procesa solicitudes explícitas del chat."""
    accion, separador, contenido = pregunta.partition(":")
    accion = normalizar_para_revision(accion)
    if separador and accion in {"disponibilidad", "solicitar hora"}:
        campos = [campo.strip() for campo in contenido.split("|")]
    else:
        consulta = interpretar_agenda(pregunta)
        if consulta is None or isinstance(consulta, str):
            return consulta
        accion, campos = consulta

    preparar_registro()
    consultar, solicitar = crear_herramientas_agenda()

    # Una solicitud cambia la base de datos. Exigimos una acción explícita
    # y los cuatro datos, para que una pregunta informativa no cree una cita.
    try:
        if accion == "disponibilidad" and len(campos) == 2:
            servicio, fecha = campos
            resultado = consultar.invoke({"servicio": servicio, "fecha": fecha})
        elif accion == "solicitar hora" and len(campos) == 4:
            servicio, fecha, hora, contacto = campos
            resultado = solicitar.invoke({
                "servicio": servicio, "fecha": fecha,
                "hora": hora, "contacto": contacto,
            })
        else:
            raise ValueError
    except (ValidationError, ValueError):
        if accion == "disponibilidad":
            return "Usa: Disponibilidad: servicio | AAAA-MM-DD"
        return "Usa: Solicitar hora: servicio | AAAA-MM-DD | HH:MM | contacto"

    if "error" in resultado:
        return resultado["error"]

    if accion == "disponibilidad":
        horas = ", ".join(hora[:5] for hora in resultado["horarios"])
        if not horas:
            return "No hay horarios disponibles para ese servicio en esa fecha."
        return f"Horarios disponibles para {resultado['servicio']}: {horas}."

    return (
        f"Solicitud {resultado['id']} registrada. "
        "Estado: pendiente de confirmación del profesional."
    )


def responder(pregunta, session_id=None):
    """Ejecuta el mismo flujo RAG con los recursos seleccionados."""
    pregunta = validar_pregunta_segura(pregunta)
    respuesta_agenda = responder_agenda(pregunta)
    if respuesta_agenda is not None:
        # La agenda consulta SQLite. Las citas se reservan para el RAG.
        return respuesta_agenda, []

    if session_id is not None:
        pregunta = pregunta_con_contexto(pregunta, session_id)
        if pregunta is None:
            return "¿Por cuál servicio estás consultando?", []

    almacen, modelo = obtener_recursos()

    # No atribuimos las respuestas simuladas al modelo de Gemini.
    nombre_modelo = MODELO if modo_rag() == "real" else "simulado"

    resultado = registrar_consulta(
        almacen,
        modelo,
        pregunta,
        k=2,
        nombre_modelo=nombre_modelo,
    )

    # Conservamos el contrato HTTP: texto y lista de fuentes sin repetir.
    fuentes = list(dict.fromkeys(resultado["fuentes_citadas"].values()))

    return resultado["respuesta"], fuentes