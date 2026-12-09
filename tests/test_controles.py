"""Pruebas de los controles de la enmienda 5 (pesos, perfil sin la ventana y columnas)."""

import numpy as np
from scipy import sparse

from pan_estilo import pan10_rasgos, pan11_rasgos
from pan_estilo.es_controles import ABLACIONES, matriz, pesos_ventana
from pan_estilo.es_propuesta import GRUPOS, rasgos
from pan_estilo.pan11_rasgos import NOMBRES
from pan_estilo.rasgos_sin_ventana import _clases, _senal_palabras, distancias


def _doc(n_ventanas: int, con_casos: bool, azar) -> dict:
    tramos = np.column_stack([np.arange(n_ventanas) * 100, np.arange(n_ventanas) * 100 + 400])
    v = {
        "tramos": tramos,
        "x": azar.random((n_ventanas, len(NOMBRES))).astype(np.float32),
        "clases": azar.random((n_ventanas, 5)).astype(np.float32),
        "estilo": azar.random((n_ventanas, 8)).astype(np.float32),
        "palabras": azar.random((n_ventanas, 1)).astype(np.float32),
    }
    return {"ventanas": {400: v}, "casos": [(0, 300)] if con_casos else []}


def test_suma_de_pesos_por_documento():
    azar = np.random.default_rng(0)
    docs = [_doc(n, c, azar) for n, c in ((10, True), (40, True), (25, False), (5, False))]
    n = [10, 40, 25, 5]
    limites = np.cumsum([0, *n])
    for esquema in ("actual", "normalizado"):
        w = pesos_ventana(docs, esquema)
        assert len(w) == sum(n)
        suma = np.array([w[a:b].sum() for a, b in zip(limites[:-1], limites[1:])])
        if esquema == "actual":  # proporcional al número de ventanas
            np.testing.assert_allclose(suma / n, w[limites[:-1]])
        else:  # constante dentro de cada clase
            np.testing.assert_allclose(suma[0], suma[1])
            np.testing.assert_allclose(suma[2], suma[3])
    # Las dos clases suman lo mismo en ambos esquemas (2 documentos de cada una)
    w = pesos_ventana(docs, "normalizado")
    np.testing.assert_allclose(w[: limites[2]].sum(), w[limites[2] :].sum())


def test_matriz_completa_igual_a_la_actual():
    azar = np.random.default_rng(1)
    d = _doc(12, True, azar)
    c = {"base": 400, "multi": False, "clases": True}
    np.testing.assert_array_equal(matriz(d), rasgos(d, c, GRUPOS))
    sin_pos = tuple(g for g in GRUPOS if g != "gramatical")
    np.testing.assert_array_equal(matriz(d, ABLACIONES["sin_ngramas_pos"]), rasgos(d, c, sin_pos))


def _conteos(azar, filas=6, columnas=40):
    m = azar.poisson(0.7, (filas, columnas)).astype(float)
    documento = m.sum(axis=0) + azar.poisson(2.0, columnas)  # el documento contiene las ventanas
    return sparse.csr_matrix(m), documento


def test_distancias_sin_ventana_contra_calculo_directo():
    azar = np.random.default_rng(2)
    v, documento = _conteos(azar)
    coseno, nd1 = distancias(v, documento, sin_ventana=True)
    for i in range(v.shape[0]):
        fila = v[i]
        resto = documento - fila.toarray().ravel()
        c, n = pan11_rasgos.distancias_a_documento(fila, resto)
        np.testing.assert_allclose([coseno[i], nd1[i]], [c[0], n[0]], rtol=1e-10)
    # Sin la opción, igual a la función original
    c, n = distancias(v, documento, sin_ventana=False)
    c0, n0 = pan11_rasgos.distancias_a_documento(v, documento)
    np.testing.assert_array_equal(c, c0)
    np.testing.assert_array_equal(n, n0)


def test_clases_y_palabras_sin_ventana_contra_calculo_directo():
    azar = np.random.default_rng(3)
    v, documento = _conteos(azar)
    clases = _clases(v, documento, sin_ventana=True)
    palabras = _senal_palabras(v, documento, sin_ventana=True)
    for i in range(v.shape[0]):
        fila = v[i]
        resto = documento - fila.toarray().ravel()
        # Columnas solo de la ventana (resto 0): clase más rara, como acuerda el módulo
        con_resto = np.where(resto > 0, resto, 1e-300)
        esperado = pan10_rasgos._clases_trigramas(fila, con_resto)
        np.testing.assert_allclose(clases[i], esperado[0], atol=1e-12)
        np.testing.assert_allclose(palabras[i], pan10_rasgos.senal_palabras(fila, resto)[0])
