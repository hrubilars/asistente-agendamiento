import os
from time import perf_counter
import requests
from dotenv import load_dotenv

# IMPORTACIONES ESPECIFICAS
import json
# IMPORTACIONES ESPECIFICAS

# Este cliente también se ejecuta directamente en los ejercicios del curso.
if __package__:
    from .perfil import CATALOGO
else:
    from perfil import CATALOGO

load_dotenv()

# FUNCIONES NUEVAS PARA TRABAJAR CON PROFESIONAL Y CONSULTA
def cargar_datos_profesional():
    ruta = CATALOGO

    try:
        with ruta.open("r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        raise RuntimeError(
            "No se encontró el archivo de datos del profesional."
        )
    except json.JSONDecodeError:
        raise RuntimeError(
            "El archivo de datos del profesional no contiene JSON válido."
        )


def crear_instrucciones_sistema(profesional):
    informacion = json.dumps(profesional, ensure_ascii=False, indent=2)

    return (
        "Actúa como asistente de atención de un profesional independiente.\n"
        "Responde en español, de forma breve y clara.\n"
        "Usa exclusivamente los datos del catálogo proporcionado.\n"
        "Si falta información, indícalo y pregunta lo necesario.\n"
        "No inventes servicios, precios ni horarios disponibles.\n"
        "No puedes consultar disponibilidad ni confirmar reservas.\n"
        "No puedes registrar, guardar, tramitar ni enviar solicitudes.\n"
        "No ofrezcas realizar esas acciones ni afirmes haberlas realizado.\n"
        "Para concretar una reserva, indica que requiere contacto "
        "directo y confirmación del profesional.\n"
        "No inventes datos de contacto que no estén en el catálogo.\n"
        "No solicites datos personales para simular una gestión.\n\n"
        "Devuelve exclusivamente un objeto JSON, sin Markdown.\n"
        "El objeto debe contener exactamente estas claves:\n"
        '- "respuesta": texto de orientación para el usuario.\n'
        '- "requiere_contacto_profesional": booleano; true cuando '
        "la consulta necesita una gestión o confirmación del profesional.\n"
        '- "reserva_confirmada": booleano; siempre false, porque '
        "esta aplicación no confirma reservas.\n\n"
        f"CATÁLOGO DEL PROFESIONAL:\n{informacion}"
    )


def preparar_consulta(consulta, profesional):
    if not consulta.strip():
        raise ValueError("La consulta no puede estar vacía")

    informacion = json.dumps(profesional, ensure_ascii=False, indent=2)

    return (
        "Actúa como asistente de atención de un profesional independiente.\n"
        "Responde en español, de forma breve y clara.\n"
        "Usa exclusivamente los datos del profesional que se entregan abajo.\n"
        "Si falta información, indícalo y pregunta lo necesario.\n"
        "No inventes servicios, precios ni horarios disponibles.\n"
        "No confirmes reservas: solo orienta sobre la solicitud.\n\n"
        f"DATOS DEL PROFESIONAL:\n{informacion}\n\n"
        f"CONSULTA DEL USUARIO:\n{consulta}"
    )
# FIN FUNCIONES NUEVAS PARA TRABAJAR CON PROFESIONAL Y CONSULTA

def armar_peticion(
    pregunta,
    modelo="gemini-3.5-flash-lite",
    system_instruction=None,
):
    if not isinstance(pregunta, str) or not pregunta.strip():
        raise ValueError("La pregunta no puede estar vacía")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Falta configurar GEMINI_API_KEY en .env")

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{modelo}:generateContent?key={api_key}"
    )

    body = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": pregunta.strip()}],
            }
        ]
    }

    if system_instruction:
        body["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }
        body["generationConfig"] = {
            "responseMimeType": "application/json"
        }

    return url, body


def enviar_peticion(url, body):
    """Envía la petición y clasifica los errores para decidir si reintentar."""

    # Un timeout o un problema de conexión puede ser temporal.
    try:
        respuesta = requests.post(
            url,
            json=body,
            timeout=(10, 90),
        )
    except requests.exceptions.Timeout:
        raise TimeoutError(
            "Se agotó el tiempo de espera del servicio."
        ) from None
    except requests.exceptions.ConnectionError:
        raise TimeoutError(
            "No se pudo conectar con el servicio."
        ) from None
    except requests.exceptions.RequestException:
        raise RuntimeError(
            "No se pudo completar la petición al servicio."
        ) from None

    # Revisar el estado HTTP antes de procesar una respuesta exitosa.
    if respuesta.status_code != 200:
        try:
            error_api = respuesta.json().get("error", {})
            detalle = json.dumps(error_api, ensure_ascii=False)
        except (ValueError, AttributeError):
            detalle = "El servicio no entregó detalles en JSON."

        # Evitar que la clave aparezca en el mensaje de error.
        clave = os.getenv("GEMINI_API_KEY")
        if clave:
            detalle = detalle.replace(clave, "[CLAVE OCULTA]")

        # Conservar la espera sugerida por el proveedor, si existe.
        espera = respuesta.headers.get("Retry-After")
        if espera:
            detalle += f" | Retry-After: {espera}"

        mensaje = f"HTTP {respuesta.status_code}: {detalle}"

        # Reintentar no corrige una credencial inválida o sin permisos.
        if respuesta.status_code in (401, 403):
            raise ValueError(
                "Credencial inválida o sin permiso. "
                "Revisa GEMINI_API_KEY y los permisos del proyecto."
            )

        # Usamos TimeoutError para identificar fallos potencialmente temporales.
        if respuesta.status_code == 429 or 500 <= respuesta.status_code < 600:
            raise TimeoutError(mensaje)

        raise RuntimeError(mensaje)

    # Una respuesta HTTP exitosa también debe contener un objeto JSON válido.
    try:
        datos = respuesta.json()
    except ValueError:
        raise RuntimeError(
            "La respuesta del servicio no contiene JSON válido."
        ) from None

    if not isinstance(datos, dict):
        raise RuntimeError(
            "La respuesta del servicio debe ser un objeto JSON."
        )

    return datos


def extraer_texto(datos):
    try:
        return datos["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        raise RuntimeError(
            "La respuesta no trae el texto generado en el lugar esperado."
        )

def parsear_respuesta_json(texto):
    try:
        datos = json.loads(texto)
    except json.JSONDecodeError as error:
        raise ValueError(
            "El modelo no devolvió un JSON válido."
        ) from error

    if not isinstance(datos, dict):
        raise ValueError("La respuesta debe ser un objeto JSON.")

    claves_esperadas = {
        "respuesta",
        "requiere_contacto_profesional",
        "reserva_confirmada",
    }

    if set(datos) != claves_esperadas:
        raise ValueError(
            "El JSON no contiene exactamente las claves esperadas."
        )

    if not isinstance(datos["respuesta"], str):
        raise ValueError("'respuesta' debe ser un texto.")

    if not datos["respuesta"].strip():
        raise ValueError("'respuesta' no puede estar vacía.")

    for clave in (
        "requiere_contacto_profesional",
        "reserva_confirmada",
    ):
        if not isinstance(datos[clave], bool):
            raise ValueError(f"'{clave}' debe ser un booleano.")

    if datos["reserva_confirmada"]:
        raise ValueError(
            "El modelo afirmó una reserva que la aplicación no puede confirmar."
        )

    return datos

def calcular_costo(datos, precio_entrada, precio_salida):
    try:
        uso = datos["usageMetadata"]

        tokens_entrada = uso["promptTokenCount"]
        tokens_salida = uso["candidatesTokenCount"]
        tokens_razonamiento = uso.get("thoughtsTokenCount", 0)

        costo = (
            tokens_entrada * precio_entrada
            + (tokens_salida + tokens_razonamiento) * precio_salida
        )

        return costo

    except KeyError:
        raise RuntimeError(
            "La respuesta no incluye los datos de uso necesarios "
            "para calcular el costo."
        )

def obtener_dato_de_prueba(
    pregunta,
    modelo="gemini-3.5-flash-lite",
    system_instruction=None,
):
    url, body = armar_peticion(
        pregunta,
        modelo=modelo,
        system_instruction=system_instruction,
    )

    # Medir la duración de la petición al servicio.
    inicio = perf_counter()
    datos = enviar_peticion(url, body)
    latencia = perf_counter() - inicio

    # Confirmar que la respuesta contiene texto.
    texto = extraer_texto(datos)

    # Tarifas estándar de gemini-3.5-flash-lite:
    # USD 0.30 por millón de tokens de entrada.
    # USD 2.50 por millón de tokens de salida y razonamiento.
    costo = calcular_costo(
        datos,
        precio_entrada=0.30 / 1_000_000,
        precio_salida=2.50 / 1_000_000,
    )

    print(f"Modelo solicitado: {modelo}")
    print(f"Latencia de la petición: {latencia:.2f} segundos")
    print(f"Costo estimado de la operación: ${costo:.6f} USD")

    return texto

#try:
#    resultado = obtener_dato_de_prueba(
#       "Confirma en una frase corta que esta conexión funciona."
#    )
#    print(resultado)
#except (ValueError, RuntimeError) as error:
#    print("No se pudo completar la operación:", error)

if __name__ == "__main__":
    try:
        profesional = cargar_datos_profesional()
        instrucciones = crear_instrucciones_sistema(profesional)

        print("Asistente de atención y solicitudes de hora")
        print("Esta versión no confirma ni registra reservas.\n")

        consulta = input("Escribe tu consulta: ")

        resultado = obtener_dato_de_prueba(
            consulta,
            system_instruction=instrucciones,
        )

        datos_respuesta = parsear_respuesta_json(resultado)

        print("\nJSON validado:")
        print(json.dumps(
            datos_respuesta,
            indent=2,
            ensure_ascii=False,
        ))

    # Mostrar los errores controlados sin imprimir un traceback al usuario.
    except (ValueError, RuntimeError, TimeoutError) as error:
        print("No se pudo completar la operación:", error)