"""Pruebas de los rasgos calculados en español sin alterar los de inglés."""

from multiprocessing import get_context

from pan_estilo import pan11_rasgos
from pan_estilo.es_rasgos import activar, rasgos_documento
from pan_estilo.pan11_datos import DocumentoPlagio


def test_rasgos_en_espanol_sin_tocar_el_ingles(tmp_path):
    ruta = tmp_path / "d.txt"
    frase = "¿Cómo se midió la presión en el laboratorio? La señal «estable» según el año. "
    ruta.write_text(frase * 120, encoding="utf-8")
    doc = DocumentoPlagio("d", ruta, [(0, 80)], "a")
    # Proceso aparte: `activar` cambia módulos y no debe afectar a las demás pruebas
    with get_context("spawn").Pool(1, initializer=activar) as pool:
        r = pool.apply(rasgos_documento, (doc,))
    v = r["ventanas"][400]
    assert len(v["x"]) and v["estilo"][:, 2].min() > 0.3  # palabras funcionales en español
    assert len(r["oraciones"]["tramos"]) == len(r["oraciones"]["corregida"]) > 100
    assert pan11_rasgos.MODELO_SPACY == "en_core_web_sm"
