"""Verifica las seis condiciones del registro de ejecución del Core 41.

Lee la evidencia que dejó registrar_ejecucion.py y comprueba que siga
siendo coherente con el código, los escenarios y las notas manuales.
Devuelve 0 cuando pasan las seis comprobaciones y 1 cuando falla alguna.
"""

import re
from subprocess import CalledProcessError

from escenarios import ESCENARIOS
from registrar_ejecucion import FIN, INICIO, REGISTRO, comando


TITULOS_MANUALES = (
    "Qué se observó",
    "Qué no se probó",
    "Siguiente paso",
)
MINIMO_CARACTERES = 40

# Detectamos el formato conocido de una clave de Google y asignaciones que
# podrían contener credenciales. Si encontramos una, omitimos su valor del mensaje.
PATRON_CLAVE = re.compile(
    r"AIza[0-9A-Za-z_-]{35}"
    r"|(?im:\b[A-Z0-9_]*(?:API_KEY|TOKEN|SECRET|PASSWORD)\s*=\s*"
    r"""["']?[A-Za-z0-9_./+=-]{8,})"""
)


def estructura():
    """REG-1. Separa la evidencia generada de las secciones manuales."""
    texto = REGISTRO.read_text(encoding="utf-8")

    # Cada marca debe aparecer una sola vez. Así evitamos validar datos
    # de una zona automática duplicada o mezclada con el texto manual.
    if texto.count(INICIO) != 1 or texto.count(FIN) != 1:
        raise ValueError("Debe haber una marca de inicio y una de fin.")

    _, _, resto = texto.partition(INICIO)
    automatico, fin, manual = resto.partition(FIN)
    if not fin or not automatico.strip():
        raise ValueError("La sección automática está vacía o sus marcas están desordenadas.")

    secciones = {}
    for titulo in TITULOS_MANUALES:
        # El cuerpo de cada sección termina en el próximo título de nivel 2
        # o al final del archivo. Solo buscamos títulos debajo de AUTO:FIN.
        patron = rf"^## {re.escape(titulo)}[ \t]*\n(.*?)(?=^## |\Z)"
        coincidencias = re.findall(patron, manual, re.MULTILINE | re.DOTALL)
        if len(coincidencias) != 1:
            raise ValueError(f"Debe haber una sola sección «{titulo}» después de AUTO:FIN.")
        secciones[titulo] = coincidencias[0].strip()

    return texto, automatico, secciones


def manual_completo(secciones):
    """REG-2. Comprueba que las tres secciones tengan contenido propio."""
    for titulo, contenido in secciones.items():
        # El generador deja [COMPLETAR] al crear el archivo por primera vez.
        # El mínimo de longitud viene de la actividad del Core 41.
        if "[COMPLETAR]" in contenido or len(contenido) < MINIMO_CARACTERES:
            raise ValueError(f"Completa «{titulo}» con al menos {MINIMO_CARACTERES} caracteres.")

    return "las tres secciones manuales están completas"


def commit_vigente(automatico):
    """REG-3. Comprueba que el código corresponda a la ejecución registrada."""
    fila = re.search(
        r"^\| Commit del código \| ([0-9a-f]{7,40}) \(sin cambios\) \|$",
        automatico,
        re.MULTILINE,
    )
    if not fila:
        raise ValueError("El registro debe identificar un commit ejecutado sin cambios.")

    commit = fila.group(1)
    comando("git", "cat-file", "-e", f"{commit}^{{commit}}")

    # El registro se confirma después del código. La actividad permite
    # cambios en docs/ entre el commit de la corrida y esta comprobación.
    cambios = comando(
        "git", "diff", "--name-only", commit, "--", ".", ":(exclude)docs/**"
    )

    # git diff omite archivos nuevos que todavía no se agregaron al índice.
    # Los buscamos aparte porque también pueden cambiar lo que se ejecuta.
    nuevos = comando(
        "git", "ls-files", "--others", "--exclude-standard",
        "--", ".", ":(exclude)docs/**",
    )
    archivos = (cambios + "\n" + nuevos).strip().splitlines()
    if archivos:
        raise ValueError(f"El código cambió desde {commit}: {', '.join(archivos[:3])}.")

    return f"el código coincide con el commit {commit}"


def cifras_coherentes(automatico):
    """REG-4. Contrasta el resumen con la tabla y el banco de escenarios."""
    escenarios = re.search(r"Escenarios: (\d+) de (\d+) cumplidos", automatico)
    pruebas = re.search(r"Pruebas automáticas: (\d+) pasan, (\d+) fallan", automatico)
    if not escenarios or not pruebas:
        raise ValueError("Faltan los totales de escenarios o pruebas.")

    filas = re.findall(
        r"^\| (E-\d+) \| ([^|]+?) \| ([^|]+?) \|$",
        automatico,
        re.MULTILINE,
    )
    esperados = {caso["id"]: caso["categoria"] for caso in ESCENARIOS}
    registrados = {codigo: categoria.strip() for codigo, categoria, _ in filas}

    # Contar las filas por sí solo dejaría pasar un escenario repetido
    # en lugar de otro. Revisamos los IDs y sus categorías.
    if len(filas) != len(registrados) or registrados != esperados:
        raise ValueError("Los casos de la tabla no coinciden con escenarios.py.")

    cumplidos, total = map(int, escenarios.groups())
    pasan = sum(resultado.strip() == "pasa" for _, _, resultado in filas)
    aprobadas, fallidas = map(int, pruebas.groups())

    # El generador solo escribe el registro si la corrida salió bien.
    # Por eso cada caso registrado debe figurar como aprobado.
    if (cumplidos, total) != (pasan, len(filas)) or pasan != total:
        raise ValueError("Las cifras del registro no coinciden con los escenarios aprobados.")
    if aprobadas == 0 or fallidas:
        raise ValueError("El registro debe mostrar pruebas aprobadas y cero fallos.")

    return f"{cumplidos} de {total} escenarios y {aprobadas} pruebas aprobadas"


def respaldos_declarados(automatico, limites):
    """REG-5. Exige explicar cada componente que corrió en modo respaldo."""
    # Elegimos el modo simulado para esta corrida. El requisito de explicar
    # un respaldo se activa cuando una fila declara el modo «respaldo».
    respaldos = re.findall(
        r"^\| ([^|]+?) \| respaldo \|", automatico, re.MULTILINE
    )

    limites = limites.casefold()
    for componente in respaldos:
        nombre = componente.strip()
        if nombre.casefold() not in limites or "respaldo" not in limites:
            raise ValueError(f"Declara el respaldo de {nombre} en «Qué no se probó».")

    return f"respaldos declarados: {len(respaldos)}"


def sin_secretos(texto):
    """REG-6. Revisa patrones de secretos y archivos .env versionados."""
    if PATRON_CLAVE.search(texto):
        raise ValueError("El registro contiene un posible secreto.")

    # Se consulta el índice de Git. Un .env local e ignorado es válido para
    # ejecutar el proyecto y queda fuera de esta comprobación.
    if comando("git", "ls-files", "--", ".env", ":(glob)**/.env"):
        raise ValueError("Hay un archivo .env versionado.")

    return "registro sin patrones de secretos y archivos .env fuera de Git"


def comprobar(codigo, descripcion, prueba, *args):
    """Ejecuta una regla e informa su resultado antes de pasar a la siguiente."""
    try:
        evidencia = prueba(*args)
    except CalledProcessError as error:
        # comando() usa check=True. Si Git falla, informamos el código
        # de salida y seguimos con las reglas que aún se pueden comprobar.
        print(f"FALLA {codigo} {descripcion} -> Git devolvió el código {error.returncode}.")
        return False
    except (OSError, ValueError) as error:
        print(f"FALLA {codigo} {descripcion} -> {error}")
        return False

    print(f"PASA  {codigo} {descripcion} -> {evidencia}")
    return True


def main():
    """Lee el registro una vez y resume las seis comprobaciones."""
    try:
        texto, automatico, secciones = estructura()
    except (OSError, ValueError) as error:
        # Sin una estructura válida, no podemos identificar de forma
        # confiable los datos que necesitan las comprobaciones siguientes.
        print(f"FALLA REG-1 estructura del registro -> {error}")
        return 1

    print("PASA  REG-1 estructura del registro -> zona automática y tres secciones manuales")
    comprobaciones = (
        ("REG-2", "secciones manuales", manual_completo, secciones),
        ("REG-3", "commit vigente", commit_vigente, automatico),
        ("REG-4", "cifras coherentes", cifras_coherentes, automatico),
        (
            "REG-5", "respaldos declarados", respaldos_declarados,
            automatico, secciones["Qué no se probó"],
        ),
        ("REG-6", "sin secretos", sin_secretos, texto),
    )

    aprobadas = 1
    for codigo, descripcion, prueba, *args in comprobaciones:
        aprobadas += comprobar(codigo, descripcion, prueba, *args)

    print(f"\n{aprobadas} de 6 comprobaciones cumplidas")
    return 0 if aprobadas == 6 else 1


if __name__ == "__main__":
    raise SystemExit(main())