"""Pruebas de las medidas de PAN (precisión, cobertura, granularidad y plagdet)."""

import numpy as np
import pytest

from pan_estilo.pan11_medidas import evaluar, plagdet


def test_deteccion_perfecta():
    r = evaluar([[(0, 100)]], [[(0, 100)]])
    assert r == {"plagdet": 1.0, "precision": 1.0, "recall": 1.0, "granularidad": 1.0}


def test_casos_vacios():
    assert evaluar([[]], [[]])["precision"] == 1.0
    assert evaluar([[(0, 10)]], [[]])["plagdet"] == 0.0
    assert evaluar([[]], [[(0, 10)]])["plagdet"] == 0.0


def test_media_macro_por_caso_y_por_deteccion():
    # Dos casos; solo se detecta la mitad del primero, con una detección exacta
    r = evaluar([[(0, 100), (200, 210)]], [[(0, 50)]])
    assert r["recall"] == pytest.approx(0.25)
    assert r["precision"] == 1.0
    # Detección del doble de largo que el caso
    assert evaluar([[(0, 100)]], [[(0, 200)]])["precision"] == pytest.approx(0.5)


def test_granularidad_penaliza_fragmentar():
    r = evaluar([[(0, 100)]], [[(0, 50), (50, 100)]])
    assert r["granularidad"] == 2.0
    assert r["recall"] == 1.0
    assert r["plagdet"] == pytest.approx(0.63092975)


def test_documentos_no_se_mezclan():
    r = evaluar([[(0, 10)], []], [[], [(0, 10)]])
    assert r["recall"] == 0.0 and r["precision"] == 0.0


def test_solapes_no_cuentan_doble():
    assert evaluar([[(0, 100)]], [[(0, 60), (40, 100)]])["recall"] == 1.0


def test_cifras_del_cuadro_oficial_son_coherentes():
    # Oberreuter (PAN 2011): P=.31, R=.34, gran=1.00 -> plagdet ≈ .33 (cifras redondeadas)
    p, r = 0.31, 0.34
    assert plagdet(2 * p * r / (p + r), 1.0) == pytest.approx(0.33, abs=0.01)


def test_coincide_con_calculo_caracter_a_caracter():
    rng = np.random.default_rng(0)

    def tramos():
        return [(int(a), int(a + rng.integers(1, 40))) for a in rng.integers(0, 200, 4)]

    def mascara(ts):
        m = np.zeros(300, dtype=bool)
        for a, b in ts:
            m[a:b] = True
        return m

    for _ in range(200):
        c, d = tramos(), tramos()
        r = evaluar([c], [d])
        assert r["recall"] == pytest.approx(np.mean([mascara(d)[a:b].mean() for a, b in c]))
        assert r["precision"] == pytest.approx(np.mean([mascara(c)[a:b].mean() for a, b in d]))
