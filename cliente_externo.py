"""Ejecuta la tabla de casos contra una API que está en marcha."""

import sys

import httpx2

from casos import CASOS, ejecutar_caso


def probar_servicio(base_url):
    """Envía los casos por HTTP y muestra sus resultados."""

    cumplidos = 0

    # Nuestro servicio consulta un proveedor de IA: usamos una espera
    # mayor que los 90 segundos configurados para el modelo.
    with httpx2.Client(base_url=base_url, timeout=120) as cliente:
        for caso in CASOS:
            try:
                correcto, estado, _ = ejecutar_caso(cliente, caso)
                evidencia = (
                    f"esperado HTTP {caso['estado']}, "
                    f"obtenido HTTP {estado}"
                )
            except httpx2.HTTPError as error:
                # Mostramos el tipo de fallo de comunicación sin
                # imprimir cuerpos de respuesta ni detalles internos.
                correcto = False
                evidencia = f"fallo de comunicación: {type(error).__name__}"

            resultado = "PASA" if correcto else "FALLA"
            print(
                f"{resultado} {caso['id']} — "
                f"{caso['descripcion']} ({evidencia})"
            )

            cumplidos += int(correcto)

    print(f"\n{cumplidos} de {len(CASOS)} casos cumplidos")
    return cumplidos == len(CASOS)


def main():
    """Permite elegir la dirección del servicio desde la terminal."""

    base_url = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "http://127.0.0.1:8000"
    )

    correcto = probar_servicio(base_url)

    # El código de salida permite que otros scripts detecten
    # automáticamente si hubo alguna prueba fallida.
    return 0 if correcto else 1


if __name__ == "__main__":
    raise SystemExit(main())