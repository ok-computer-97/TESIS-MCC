"""Rasgos y modelos supervisados sobre PAN26 (ver 08_pan26_supervisado.md)."""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .analisis_v2 import analizar_documentos
from .datos import Documento
from .decision import z_por_documento
from .metodos import calcular_puntuaciones, matriz_supervisada
from .propuesta import VENTANAS, variantes
from .propuesta_v2 import distancias_v2

SENALES = ("car", "pos", "func", "punt", "long", "lev", "funcsec", "mascara", "pos3")
COLUMNAS_DISTANCIA = [f"{s}_w{w}" for s in SENALES for w in VENTANAS]
CANDIDATOS = ("lr_distancias", "gbm_distancias", "gbm_basico", "gbm_completo")
DOCS_POR_BLOQUE = 500  # los vectorizadores no tienen estado: trocear no cambia el resultado


def rasgos(docs: list[Documento], nombre: str, procesos: int, nombre_v1: str) -> dict:
    """Matrices de rasgos y puntuaciones de referencia, calculadas por bloques."""
    analisis = analizar_documentos(docs, nombre, procesos)
    bloques, inicio = [], 0
    for i in range(0, len(docs), DOCS_POR_BLOQUE):
        parte = docs[i : i + DOCS_POR_BLOQUE]
        n_oraciones = sum(len(d.oraciones) for d in parte)
        tabla = analisis.iloc[inicio : inicio + n_oraciones]
        inicio += n_oraciones
        bloques.append(_rasgos_bloque(parte, tabla, nombre_v1))
    return {k: np.concatenate([b[k] for b in bloques]) for k in bloques[0]}


def _rasgos_bloque(docs, analisis, nombre_v1: str) -> dict:
    originales, corregidas = distancias_v2(docs, analisis)
    pos = analisis.upos.tolist()
    fines = np.cumsum([len(d.oraciones) for d in docs])
    pos_docs = [pos[f - len(d.oraciones) : f] for f, d in zip(fines, docs)]
    base = calcular_puntuaciones(docs, pos_docs)
    ids = np.repeat(np.arange(len(docs)), [len(d.cambios) for d in docs])

    distancias = np.nan_to_num(corregidas[COLUMNAS_DISTANCIA].to_numpy(np.float32), nan=0.0)
    z = np.column_stack([z_por_documento(c, ids) for c in distancias.T]).astype(np.float32)
    basico = matriz_supervisada(docs, base)
    return {
        "lr_distancias": distancias,
        "gbm_distancias": distancias,
        "gbm_basico": basico,
        "gbm_completo": np.column_stack([distancias, z, basico]),
        "v1": next(x for n, _, x in variantes(originales, ids) if n == nombre_v1),
        "char_3gramas": base["char_3gramas"],
    }


def crear_modelo(nombre: str, semilla: int):
    if nombre.startswith("lr_"):
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
    return HistGradientBoostingClassifier(
        max_iter=300, learning_rate=0.05, random_state=semilla, early_stopping=False
    )
