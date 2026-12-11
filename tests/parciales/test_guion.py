"""Comprueba el tiempo del guion y su correspondencia con el ensayo."""

from pathlib import Path

from medir_guion import comprobar_guion


GUION = Path(__file__).resolve().parents[2] / "docs" / "defensa.md"


def test_acepta_el_guion_de_entrega():
    assert comprobar_guion(GUION.read_text(encoding="utf-8")) == []


def test_rechaza_un_guion_que_supera_ocho_minutos():
    texto = GUION.read_text(encoding="utf-8").replace("7:15–8:00", "7:15–8:01")
    assert any("ocho minutos" in error for error in comprobar_guion(texto))


def test_rechaza_dos_pasos_intercambiados():
    texto = GUION.read_text(encoding="utf-8")
    # Intercambiamos las filas completas para conservar el contenido de cada paso.
    filas = texto.splitlines()
    primero = next(i for i, fila in enumerate(filas) if fila.startswith("| 01 |"))
    segundo = next(i for i, fila in enumerate(filas) if fila.startswith("| 02 |"))
    filas[primero], filas[segundo] = filas[segundo], filas[primero]
    assert any("orden del ensayo" in error for error in comprobar_guion("\n".join(filas)))
