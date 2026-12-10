"""Pruebas de los rasgos y sistemas de PAN-PC-10: señal de palabras, posprocesado y pesos."""

import numpy as np

from pan_estilo.pan10_rasgos import matriz_palabras, rasgos_nuevos, senal_palabras
from pan_estilo.pan10_sistemas import pesos_documento, posprocesar, rasgos, suavizar
from pan_estilo.pan11_rasgos import TAMANOS, _ventanas


def test_senal_baja_para_palabras_exclusivas():
    palabras = ["casa"] * 50 + ["zorro"] * 50
    m = matriz_palabras(palabras)
    documento = np.asarray(m.sum(axis=0)).ravel() + np.array([50, 0])  # "casa" también fuera
    s = senal_palabras(m, documento)
    assert np.allclose(s, [1 / 3, 0])  # (100-50)/(100+50) y palabra exclusiva


def test_matriz_palabras_limpia_como_el_articulo():
    m = matriz_palabras(["Don't", "dont", "1984", "..."])
    assert m.shape == (1, 1) and m.sum() == 2


def test_posprocesar_une_y_filtra():
    tramos = np.array([[0, 100], [100, 200], [500, 600], [5000, 5010]])
    marcadas = np.ones(4, dtype=bool)
    assert posprocesar(tramos, marcadas, 0, 0) == [(0, 200), (500, 600), (5000, 5010)]
    assert posprocesar(tramos, marcadas, 300, 100) == [(0, 600)]


def test_suavizar_conserva_longitud_y_bordes():
    p = np.array([0.0, 0.0, 3.0, 0.0, 0.0])
    assert np.allclose(suavizar(p, 3), [0, 1, 1, 1, 0])
    assert np.allclose(suavizar(np.ones(7), 5), 1)
    assert len(suavizar(np.ones(2), 5)) == 2


def test_pesos_equilibran_los_grupos():
    docs = [{"casos": [(0, 1)]}] + [{"casos": []}] * 4
    w = pesos_documento(docs)
    assert w[0] == 1 and np.isclose(w[1:].sum(), 1)


def test_rasgos_nuevos_alineados_con_las_ventanas():
    texto = " ".join(f"palabra{'abc'[i % 3]} Otra, {i}." for i in range(700))
    base = _ventanas(texto, [(0, 10, "NOUN", "x", "x")], [(0, "palabra", "NOUN")])
    extra = rasgos_nuevos(texto)
    for tam in TAMANOS:
        v = {**base[tam], **extra[tam]}
        n = len(v["tramos"])
        assert all(len(v[k]) == n and np.isfinite(v[k]).all() for k in extra[tam])
        assert np.allclose(v["clases"].sum(axis=1), 1)
    d = {"ventanas": {t: {**base[t], **extra[t]} for t in TAMANOS}}
    x = rasgos(d, 400, ("multi", "clases", "estilo", "palabras"))
    assert x.shape == (len(d["ventanas"][400]["tramos"]), 31 * 1 + 60 + 10 + 16 + 2)
