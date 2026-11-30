"""Conecta el servicio HTTP con el RAG existente del proyecto."""

import os
from threading import Lock

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from cadena_asistente import MODELO
from indexar_corpus import INDICE, RAIZ
from logging_rag import configurar_logger
from recuperar_corpus import abrir_indice
from registro_rag import registrar_consulta
from seguridad_rag import validar_pregunta_segura


# Los recursos se conservan durante la ejecución del servidor.
# Importar este archivo no abre Chroma ni construye el cliente de Gemini.
_recursos = None

# Evita inicializaciones simultáneas si llegan dos primeras consultas
# al mismo tiempo. No bloquea las consultas posteriores al RAG.
_bloqueo_inicializacion = Lock()


def obtener_recursos():
    """Prepara el índice y el modelo una vez por proceso del servidor."""
    global _recursos

    with _bloqueo_inicializacion:
        # Si ya se prepararon, reutilizamos los mismos objetos.
        if _recursos is not None:
            return _recursos

        # Buscar .env desde la raíz evita depender de la carpeta
        # desde la que se inició el servidor.
        load_dotenv(RAIZ / ".env")
        clave = os.getenv("GEMINI_API_KEY")

        if not clave:
            raise RuntimeError("Falta configurar GEMINI_API_KEY.")

        # El servicio abre el índice existente; no vuelve a indexar.
        if not (INDICE / "chroma.sqlite3").is_file():
            raise RuntimeError(
                "No se encontró el índice. Ejecuta primero "
                "'python indexar_corpus.py indexar'."
            )

        almacen = abrir_indice(clave)

        modelo = ChatGoogleGenerativeAI(
            model=MODELO,
            api_key=clave,
            vertexai=False,
            timeout=90,
            max_retries=0,
        )

        # Mantener los logs operativos en la carpeta excluida de Git.
        configurar_logger(archivo=RAIZ / "logs" / "rag.jsonl")

        # Guardar solo después de completar la preparación.
        # Si algo falla antes, una próxima consulta podrá intentarlo.
        _recursos = (almacen, modelo)
        return _recursos


def responder(pregunta):
    """Devuelve el texto y las fuentes citadas por el RAG."""
    # Rechazar entradas inválidas antes de preparar recursos.
    pregunta = validar_pregunta_segura(pregunta)

    almacen, modelo = obtener_recursos()

    # Reutilizar el flujo que ya registra tiempos, tokens, costo
    # y eventos relacionados mediante un mismo trace_id.
    resultado = registrar_consulta(
        almacen,
        modelo,
        pregunta,
        k=2,
        nombre_modelo=MODELO,
    )

    # El RAG devuelve un diccionario de número de cita -> documento.
    # La API necesita una lista de documentos; eliminamos duplicados
    # conservando el orden. El texto mantiene sus citas originales.
    fuentes = list(dict.fromkeys(resultado["fuentes_citadas"].values()))

    # No guardamos preguntas ni respuestas en archivos de evaluación
    # automáticamente: esta es la ejecución del servicio.
    return resultado["respuesta"], fuentes