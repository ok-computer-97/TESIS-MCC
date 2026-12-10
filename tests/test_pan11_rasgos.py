"""Pruebas de los rasgos de PAN-PC-11: distancias, método de 2009 y ventanas."""

import numpy as np
from scipy import sparse

from pan_estilo.pan11_rasgos import (
    _mediana_a_referencias,
    _publicada,
    distancias_a_documento,
    rasgos_documento,
    stamatatos,
)


def test_nd1_contra_formula_directa():
    rng = np.random.default_rng(1)
    v = rng.integers(0, 4, size=(6, 30)).astype(float)
    doc = v.sum(axis=0) + 1
    cos, nd1 = distancias_a_documento(sparse.csr_matrix(v), doc)
    for i, fila in enumerate(v):
        g = fila > 0
        a, b = fila[g] / fila.sum(), doc[g] / doc.sum()
        assert np.isclose(nd1[i], ((2 * (a - b) / (a + b)) ** 2).sum() / (4 * g.sum()))
        assert np.isclose(cos[i], 1 - fila @ doc / np.linalg.norm(fila) / np.linalg.norm(doc))


def test_stamatatos_detecta_tramo_distinto():
    texto = "the cat sat on the mat. " * 400 + "ZYXW QKJV BNMP " * 150 + "the cat sat. " * 400
    r = stamatatos(texto)
    centro = r["tramos"][np.argmax(r["sc"])].mean()
    assert 9600 <= centro <= 9600 + 2250
    assert r["tramos"][-1, 1] == len(texto)


def test_publicada_equivale_a_mediana_explicita():
    largos = np.array([3, 9, 9, 1, 20, 7], dtype=np.float32)
    s = largos[:, None] + largos[None, :]
    esperado = [np.median(np.delete(s[i], i)) for i in range(len(largos))]
    assert np.allclose(_publicada(largos), esperado)
    assert np.allclose(
        _publicada(largos[:5]), [np.median(np.delete(s[i, :5], i)) for i in range(5)]
    )


def test_mediana_excluye_la_propia_oracion():
    assert _mediana_a_referencias(["AB", "CD", "CD"]).tolist() == [1.0, 0.5, 0.5]


def test_ventanas_y_desfases(tmp_path):
    from pan_estilo.pan11_datos import DocumentoPlagio

    ruta = tmp_path / "d.txt"
    ruta.write_text("﻿" + "He went home to see the dog, and then he slept. " * 200, "utf-8")
    doc = DocumentoPlagio("d", ruta, [(0, 47)], "Autor")
    r = rasgos_documento(doc)
    for v in r["ventanas"].values():
        assert v["tramos"][0, 0] == 0
        assert v["tramos"][-1, 1] == len(doc.texto().rstrip())
        assert np.isfinite(v["x"]).all()
    assert r["oraciones"]["tramos"][0].tolist() == [0, 47]


def test_mediana_con_referencias_contra_calculo_directo(monkeypatch):
    from rapidfuzz.distance import Levenshtein

    from pan_estilo import pan11_rasgos

    monkeypatch.setattr(pan11_rasgos, "MAX_REFERENCIAS", 8)
    rng = np.random.default_rng(2)
    cadenas = ["".join(rng.choice(list("ABCD"), rng.integers(1, 9))) for _ in range(30)]
    ref = np.unique(np.linspace(0, 29, 8).round().astype(int))
    esperado = [
        np.median([Levenshtein.normalized_distance(c, cadenas[j]) for j in ref if j != i])
        for i, c in enumerate(cadenas)
    ]
    assert np.allclose(pan11_rasgos._mediana_a_referencias(cadenas), esperado)


def test_matriz_de_conteos_y_pliegues_por_autor():
    from pan_estilo.pan11_experimento import pliegues_por_autor
    from pan_estilo.pan11_sistemas import aplicar, conteos, matriz_conteos

    rng = np.random.default_rng(3)
    tramos = np.column_stack([np.arange(0, 500, 50), np.arange(100, 600, 50)])
    sistema = [(tramos, rng.random(10)) for _ in range(6)]
    casos = [[(100, 220)], [], [(0, 90), (400, 480)], [], [(50, 60)], []]
    for regla in ("global", "documento"):
        rejilla, m = matriz_conteos(sistema, casos, regla)
        j = len(rejilla) // 2
        assert np.allclose(m[j], conteos(casos, aplicar(sistema, regla, rejilla[j])))

    docs = [{"id": str(i), "autor": f"a{i % 13}"} for i in range(100)]
    pliegue = pliegues_por_autor(docs, 42)
    assert all(len({pliegue[i] for i in range(100) if i % 13 == a}) == 1 for a in range(13))
    assert set(pliegue) == set(range(10))


def test_oraciones_consecutivas_marcadas_forman_una_deteccion():
    from pan_estilo.pan11_sistemas import aplicar, sistema_oraciones_unidas

    d = {
        "oraciones": {
            "tramos": np.array([(0, 10), (11, 20), (22, 30), (31, 40)]),
            "x": np.array([5.0, 5.0, 0.0, 5.0]),
        }
    }
    assert aplicar(sistema_oraciones_unidas([d], "x"), "global", 1) == [[(0, 22), (31, 40)]]
