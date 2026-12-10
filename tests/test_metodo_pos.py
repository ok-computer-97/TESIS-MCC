"""Método de la tesis: la puntuación publicada solo depende de la longitud; la usada no."""

import random

import numpy as np
from Bio import Align

from pan_estilo.pan11_rasgos import _mediana_a_referencias, _publicada


def puntuacion_publicada(a: str, b: str) -> float:
    """Anexo B.5 de la versión anterior de la tesis, misma lógica y parámetros."""
    sa, sb = a.split("-"), b.split("-")
    mapa = {t: chr(i) for i, t in enumerate(set(sa + sb), start=65)}
    alineador = Align.PairwiseAligner()
    alineador.mode = "global"
    alineador.match_score = -1
    alineador.mismatch_score = 1
    alineador.open_gap_score = 1
    alineador.extend_gap_score = 1
    return alineador.score("".join(mapa[t] for t in sa), "".join(mapa[t] for t in sb))


def test_publicada_es_suma_de_longitudes():
    etiquetas = ["NOUN", "VERB", "ADJ", "DET", "ADP", "PRON", "ADV", "PUNCT"]
    azar = random.Random(0)
    for _ in range(500):
        a = [azar.choice(etiquetas) for _ in range(azar.randint(1, 25))]
        b = [azar.choice(etiquetas) for _ in range(azar.randint(1, 25))]
        assert puntuacion_publicada("-".join(a), "-".join(b)) == len(a) + len(b)
    assert puntuacion_publicada("NOUN-NOUN", "NOUN-NOUN") == puntuacion_publicada(
        "NOUN-NOUN", "VERB-ADJ"
    )


def test_usada_discrimina_estructura_con_igual_longitud():
    # Mismas longitudes; solo cambia la estructura de la última oración
    cadenas = ["ABCDE"] * 6 + ["EDCBA"]
    d = _mediana_a_referencias(cadenas)
    assert d[-1] > d[0] == 0
    # La publicada, en cambio, da a todas la misma puntuación
    assert len(set(_publicada(np.array([5.0] * 7)).tolist())) == 1


def test_mediana_sin_diagonal():
    # Primera oración: sin diagonal, mediana de [0, 1, 1] = 1; con ella, de [0, 0, 1, 1] = 0.5
    d = _mediana_a_referencias(["AAAA", "AAAA", "BBBB", "BBBB"])
    assert d[0] == 1.0
