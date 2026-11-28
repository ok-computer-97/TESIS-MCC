"""Pruebas de la propuesta: ventanas, picos y agrupamiento."""

import numpy as np
from scipy import sparse

from pan_estilo.datos import Documento
from pan_estilo.propuesta import (
    distancias_de_frontera,
    fronteras_por_agrupamiento,
    matrices_de_ventana,
    solo_picos,
)


def _filas(m: sparse.csr_matrix) -> list[list[int]]:
    return [sorted(m[i].indices.tolist()) for i in range(m.shape[0])]


def test_ventanas_se_recortan_y_no_cruzan_documentos():
    # Documentos de 4, 1 y 3 oraciones (índices 0-3, 4, 5-7); el de 1 oración no tiene pares
    izq, der = matrices_de_ventana(np.array([4, 1, 3]), w=2)
    assert _filas(izq) == [[0], [0, 1], [1, 2], [5], [5, 6]]
    assert _filas(der) == [[1, 2], [2, 3], [3], [6, 7], [7]]


def test_ventana_1_equivale_a_pares_consecutivos():
    izq, der = matrices_de_ventana(np.array([3, 2]), w=1)
    assert _filas(izq) == [[0], [1], [3]]
    assert _filas(der) == [[1], [2], [4]]


def test_distancias_en_rango_y_una_fila_por_par():
    docs = [
        Documento("1", ["The cat sat.", "The cat sat.", "WOW!!! no, no..."], None, None),
        Documento("2", ["Alone."], None, None),
    ]
    d = distancias_de_frontera(docs, [["ABC", "ABC", "DDD"], ["A"]])
    assert len(d) == 2
    assert d.to_numpy().min() >= -1e-6 and d.to_numpy().max() <= 1 + 1e-6
    assert d.car_w1.iloc[0] < d.car_w1.iloc[1]


def test_picos_respetan_los_documentos():
    x = np.array([0.2, 0.9, 0.5, 0.8, 0.1])
    ids = np.array([0, 0, 0, 1, 1])
    picos = solo_picos(x, ids)
    assert np.allclose(picos, [-0.8, 0.9, -0.5, 0.8, -0.9])


def test_agrupamiento_halla_un_cambio_claro_y_tolera_documentos_cortos():
    a, b = "the dog and the dog and the dog", "ZZZ!!! QQQ??? XXX; WWW:"
    docs = [Documento("1", [a] * 4 + [b] * 4, None, None), Documento("2", ["x", "y"], None, None)]
    pos = [["AAAA"] * 4 + ["MMMM"] * 4, ["A", "A"]]
    r = fronteras_por_agrupamiento(docs, pos, w=1)
    assert r.tolist() == [0, 0, 0, 1, 0, 0, 0, 0]
