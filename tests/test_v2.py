"""Pruebas de las señales v2: enmascarado, alineación y ventanas sin datos."""

from types import SimpleNamespace as T

import numpy as np
import pandas as pd
from scipy import sparse

from pan_estilo.analisis_v2 import resumir_tokens
from pan_estilo.propuesta_v2 import distancia_disponible, fusionar, vistas_nuevas


def test_enmascara_contenido_y_conserva_estructura():
    tokens = [
        T(text="The", pos_="DET"),
        T(text="dog", pos_="NOUN"),
        T(text="was", pos_="AUX"),
        T(text="  ", pos_="SPACE"),
        T(text="in", pos_="ADP"),
        T(text="Lima", pos_="PROPN"),
        T(text=",", pos_="PUNCT"),
    ]
    upos, funcionales, mascara = resumir_tokens(tokens)
    assert funcionales == "the was in"
    assert mascara == "the * was in * ,"
    assert len(upos) == len(mascara.split())  # alineados token a token


def test_sin_rasgos_es_sin_dato_y_no_distancia_maxima():
    a = sparse.csr_matrix(np.array([[0, 0], [1, 0], [1, 0], [0, 0]], dtype=float))
    b = sparse.csr_matrix(np.array([[0, 0], [1, 0], [0, 1], [1, 0]], dtype=float))
    d = distancia_disponible(a, b)
    assert np.isnan(d[[0, 3]]).all()
    assert np.allclose(d[[1, 2]], [0, 1])


def test_fusion_ignora_los_datos_faltantes():
    t = pd.DataFrame({"a": [0.2, np.nan, np.nan], "b": [0.6, 0.4, np.nan]})
    assert np.allclose(fusionar(t, ["a", "b"]), [0.4, 0.4, 0.0])


def test_dimensiones_de_las_vistas_nuevas():
    v = vistas_nuevas(pd.DataFrame({"upos": ["ABC"], "funcsec": [""], "mascara": ["the * *"]}))
    assert v["pos3"].shape == (1, 2**15) and v["pos3"].sum() == 1
    assert v["funcsec"].sum() == 0
    assert v["mascara"].sum() == 6  # 3 uni + 2 bi + 1 tri
