"""Pruebas de correctitud: métrica oficial, reglas de decisión y score publicado."""

import json
import random

import numpy as np
import pytest
from Bio import Align
from sklearn.metrics import f1_score

from pan_estilo.config import DIR_DATOS
from pan_estilo.datos import Documento, cargar_particion, leer_documento
from pan_estilo.decision import curva_f1_macro, z_por_documento
from pan_estilo.evaluacion import conteos_por_documento, metricas
from pan_estilo.metodos import calcular_puntuaciones, puntuaciones_por_documento
from pan_estilo.prediccion import escribir_soluciones

# Líneas base del Cuadro 1 del artículo oficial (medidas en el test oculto)
OFICIAL = {"easy": (0.410, 0.234), "medium": (0.489, 0.042), "hard": (0.441, 0.173)}


def _aleatorio(n=500, docs=20, semilla=0):
    rng = np.random.default_rng(semilla)
    id_doc = np.sort(np.concatenate([np.arange(docs), rng.integers(0, docs, n - docs)]))
    return rng.integers(0, 2, n), rng.integers(0, 2, n), id_doc


def test_metrica_coincide_con_sklearn():
    y, pred, id_doc = _aleatorio()
    m = metricas(conteos_por_documento(y, pred, id_doc).sum(axis=0))
    assert m["f1_macro"] == pytest.approx(f1_score(y, pred, average="macro"))


def test_curva_coincide_con_sklearn():
    rng = np.random.default_rng(1)
    x, y = rng.random(300).round(1), rng.integers(0, 2, 300)
    umbrales = np.array([-np.inf, 0.0, 0.3, 0.5, 1.0, np.inf])
    esperado = [f1_score(y, x > u, average="macro", zero_division=0) for u in umbrales]
    assert curva_f1_macro(x, y, umbrales) == pytest.approx(esperado)


@pytest.mark.skipif(not DIR_DATOS.exists(), reason="dataset no descargado")
@pytest.mark.parametrize("nivel", OFICIAL)
def test_reproduce_lineas_base_oficiales(nivel):
    docs = cargar_particion(DIR_DATOS / nivel / "validation")
    y = np.concatenate([d.cambios for d in docs])
    for valor, oficial in zip((0, 1), OFICIAL[nivel]):
        f1 = f1_score(y, np.full(len(y), valor), average="macro", zero_division=0)
        # Tolerancia: la validación y el test tienen prevalencias ligeramente distintas
        assert f1 == pytest.approx(oficial, abs=0.005)


def test_score_publicado_es_suma_de_longitudes():
    aligner = Align.PairwiseAligner()
    aligner.mode = "global"
    aligner.match_score = -1
    aligner.mismatch_score = aligner.open_gap_score = aligner.extend_gap_score = 1
    rng = random.Random(0)
    for _ in range(500):
        a, b = ("".join(rng.choices("ABCDEF", k=rng.randint(1, 30))) for _ in range(2))
        assert aligner.score(a, b) == len(a) + len(b)


def test_version_corregida_distingue_orden_y_la_publicada_no():
    # Mismas longitudes, distinta sintaxis: la publicada no puede ver diferencia alguna
    corregida, publicada = puntuaciones_por_documento(["ABCD", "ABCD", "EFGH", "ABCD"])
    assert np.all(publicada == 0)
    assert corregida.max() > 0


def test_z_por_documento():
    z = z_por_documento(np.array([1.0, 3.0, 5.0, 5.0]), np.array([0, 0, 1, 1]))
    assert z == pytest.approx([-1, 1, 0, 0])


def test_un_valor_por_par():
    docs = [Documento("1", ["a b.", "c d.", "e."], [0, 1], 2), Documento("2", ["x"], [], 1)]
    punt = calcular_puntuaciones(docs, [["A", "AB", "B"], ["A"]])
    assert all(len(v) == 2 for v in punt.values())


def test_ida_y_vuelta_formato_oficial(tmp_path):
    (tmp_path / "problem-7.txt").write_text("Uno “a”.\nDos, ñ.\nTres.", encoding="utf-8")
    doc = leer_documento(tmp_path / "problem-7.txt")
    assert doc.oraciones == ["Uno “a”.", "Dos, ñ.", "Tres."]
    escribir_soluciones([doc], np.array([1, 0]), tmp_path / "out")
    salida = json.loads((tmp_path / "out" / "solution-problem-7.json").read_text())
    assert salida == {"changes": [1, 0]}
