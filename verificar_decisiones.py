"""Comprueba que decisiones, limitaciones, riesgos y README coincidan.

Uso desde la raíz del repositorio:
    python verificar_decisiones.py

La séptima comprobación valida las fuentes de cada limitación. La revisión
cruzada con otra persona no se exige, según la confirmación de la profesora.
"""

import re
import textwrap
from pathlib import Path

from matriz_riesgos import RIESGOS


DECISIONES = Path("docs/decisiones.md")
LIMITACIONES = Path("docs/limitaciones.md")
README = Path("README.md")
CAMPOS = (
    "Estado",
    "Contexto",
    "Decisión",
    "Alternativas descartadas",
    "Costo",
)
MINIMO_DECISIONES = 5
MIN_TEXTO = 30
ID_DECISION = re.compile(r"\bD-\d{2}\b")
ID_LIMITACION = re.compile(r"LIM-\d{2}")


def leer_decisiones(texto=None):
    """Lee decisiones Markdown y devuelve sus campos agrupados por ID."""
    if texto is None:
        texto = DECISIONES.read_text(encoding="utf-8")

    decisiones = {}
    partes = re.split(r"^## (D-\d{2}) .*$", texto, flags=re.MULTILINE)

    # Los encabezados capturados quedan alternados con el cuerpo de cada ficha.
    for posicion in range(1, len(partes), 2):
        identificador = partes[posicion]
        campos = {}
        campo_actual = None

        for linea in partes[posicion + 1].splitlines():
            coincidencia = re.match(r"- \*\*(.+?):\*\*\s*(.*)", linea)
            if coincidencia:
                campo_actual = coincidencia.group(1)
                campos[campo_actual] = coincidencia.group(2).strip()
            elif campo_actual and linea.startswith("  "):
                campos[campo_actual] += " " + linea.strip()

        decisiones[identificador] = campos

    return decisiones


def leer_limitaciones(texto=None):
    """Lee las filas de seis columnas que tienen un ID LIM válido."""
    if texto is None:
        texto = LIMITACIONES.read_text(encoding="utf-8")

    limitaciones = {}
    for linea in texto.splitlines():
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if len(celdas) != 6 or not ID_LIMITACION.fullmatch(celdas[0]):
            continue

        identificador, que, origen, riesgo, efecto, decision = celdas
        limitaciones[identificador] = {
            "que": que,
            "origen": origen,
            "riesgo": riesgo,
            "efecto": efecto,
            "decision": decision,
        }

    return limitaciones


def decisiones_completas(decisiones):
    """Comprueba el mínimo de decisiones y la presencia de sus cinco campos."""
    problemas = []
    if len(decisiones) < MINIMO_DECISIONES:
        problemas.append(
            f"hay {len(decisiones)} decisiones; se requieren "
            f"al menos {MINIMO_DECISIONES}"
        )

    for identificador, campos in decisiones.items():
        faltan = [campo for campo in CAMPOS if not campos.get(campo, "").strip()]
        if faltan:
            problemas.append(f"{identificador}: faltan {', '.join(faltan)}")
        elif campos["Estado"] not in {"vigente", "reemplazada"}:
            problemas.append(f"{identificador}: estado no reconocido")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(decisiones)} decisiones con sus cinco campos"


def costos_reales(decisiones):
    """Evita alternativas vacías y costos que no explican una consecuencia."""
    problemas = []
    for identificador, campos in decisiones.items():
        for campo in ("Alternativas descartadas", "Costo"):
            if len(campos.get(campo, "").strip()) < MIN_TEXTO:
                problemas.append(f"{identificador}: {campo} demasiado corto")

    if problemas:
        return False, "; ".join(problemas)
    return True, "cada decisión explica alternativas y costo"


def readme_cita(decisiones, texto=None):
    """Cruza los IDs de decisiones del README con las fichas existentes."""
    if texto is None:
        texto = README.read_text(encoding="utf-8")

    citadas = set(ID_DECISION.findall(texto))
    esperadas = set(decisiones)
    problemas = []

    for identificador in sorted(esperadas - citadas):
        problemas.append(f"el README no cita {identificador}")
    for identificador in sorted(citadas - esperadas):
        problemas.append(f"el README cita {identificador} y no existe")
    for ruta in ("docs/decisiones.md", "docs/limitaciones.md"):
        if ruta not in texto:
            problemas.append(f"el README no enlaza {ruta}")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"el README cita {len(citadas)} decisiones y enlaza ambos documentos"


def limitaciones_completas(filas):
    """Compara las limitaciones registradas con las que declara la matriz."""
    declaradas = [
        identificador
        for riesgo in RIESGOS
        for identificador in riesgo.get("limitaciones", [])
    ]
    repetidas = sorted(
        identificador
        for identificador in set(declaradas)
        if declaradas.count(identificador) > 1
    )
    registradas = set(filas)
    esperadas = set(declaradas)
    problemas = []

    if repetidas:
        problemas.append("IDs repetidos en la matriz: " + ", ".join(repetidas))
    for identificador in sorted(esperadas - registradas):
        problemas.append(f"{identificador} está declarada y no está registrada")
    for identificador in sorted(registradas - esperadas):
        problemas.append(f"{identificador} está registrada y no está declarada")

    if problemas:
        return False, "; ".join(problemas)
    return True, f"las {len(esperadas)} limitaciones declaradas están registradas"


def limitaciones_utiles(filas):
    """Comprueba efecto, decisión y relación entre limitación y riesgo."""
    riesgos = {riesgo["id"]: riesgo for riesgo in RIESGOS}
    problemas = []

    for identificador, fila in filas.items():
        for campo in ("efecto", "decision"):
            if len(fila[campo]) < MIN_TEXTO:
                problemas.append(f"{identificador}: {campo} demasiado corto")

        riesgo = riesgos.get(fila["riesgo"])
        if riesgo is None:
            problemas.append(
                f"{identificador}: el riesgo {fila['riesgo']} no existe"
            )
            continue
        if riesgo["estado"] not in {"Parcial", "Verificado"}:
            problemas.append(
                f"{identificador}: {fila['riesgo']} no tiene estado aceptable"
            )
        if identificador not in riesgo.get("limitaciones", []):
            problemas.append(
                f"{identificador}: {fila['riesgo']} no declara esta limitación"
            )

    if problemas:
        return False, "; ".join(problemas)
    return True, "cada limitación explica su efecto, decisión y riesgo"


def readme_limitaciones(filas, texto=None):
    """Comprueba que el README enumere exactamente las limitaciones registradas."""
    if texto is None:
        texto = README.read_text(encoding="utf-8")

    citadas = set(ID_LIMITACION.findall(texto))
    esperadas = set(filas)
    faltan = sorted(esperadas - citadas)
    sobran = sorted(citadas - esperadas)
    problemas = []

    if faltan:
        problemas.append("el README no menciona " + ", ".join(faltan))
    if sobran:
        problemas.append("el README menciona IDs sin ficha: " + ", ".join(sobran))

    if problemas:
        return False, "; ".join(problemas)
    return True, f"el README menciona las {len(esperadas)} limitaciones"


def fuentes_existentes(filas):
    """Verifica que cada origen citado apunte a un archivo del repositorio."""
    problemas = []

    for identificador, fila in filas.items():
        fuentes = [fuente.strip().strip("`") for fuente in fila["origen"].split(";")]
        if not fuentes or any(not fuente for fuente in fuentes):
            problemas.append(f"{identificador}: falta el origen de la limitación")
            continue

        for fuente in fuentes:
            ruta = re.split(r"::|#", fuente, maxsplit=1)[0]
            if not Path(ruta).is_file():
                problemas.append(f"{identificador}: no existe el origen {ruta}")

    if problemas:
        return False, "; ".join(problemas)
    return True, "todas las fuentes citadas existen en el repositorio"


def main():
    """Ejecuta las siete reglas del registro y devuelve un código útil."""
    try:
        decisiones = leer_decisiones()
        limitaciones = leer_limitaciones()
        comprobaciones = [
            ("DEC-1", "decisiones", decisiones_completas(decisiones)),
            ("DEC-2", "alternativas y costos", costos_reales(decisiones)),
            ("DEC-3", "referencias del README", readme_cita(decisiones)),
            ("DEC-4", "inventario de limitaciones", limitaciones_completas(limitaciones)),
            ("DEC-5", "riesgos y efectos", limitaciones_utiles(limitaciones)),
            ("DEC-6", "limitaciones en el README", readme_limitaciones(limitaciones)),
            ("DEC-7", "fuentes de las limitaciones", fuentes_existentes(limitaciones)),
        ]
    except (OSError, ValueError) as error:
        print(f"FALLA lectura de documentos: {error}")
        return 1

    aprobadas = 0
    for codigo, nombre, (correcta, evidencia) in comprobaciones:
        marca = "PASA" if correcta else "FALLA"
        linea = f"{marca} {codigo} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 78, subsequent_indent="      "))
        aprobadas += correcta

    print(f"\n{aprobadas} de {len(comprobaciones)} comprobaciones aprobadas.")
    return 0 if aprobadas == len(comprobaciones) else 1


if __name__ == "__main__":
    raise SystemExit(main())
