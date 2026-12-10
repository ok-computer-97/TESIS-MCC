"""Señales de la propuesta v2 (ver 07_pan26_propuesta_orden_palabras.md)."""

import itertools

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize

from .datos import Documento
from .propuesta import (
    CONJUNTOS_VISTAS,
    VENTANAS,
    distancias_de_frontera,
    matrices_de_ventana,
    vistas_por_oracion,
)

NUEVAS = ("funcsec", "mascara", "pos3")
BASES = ("car+pos+func+punt", "todas")
EXTRAS = {"ninguno": (), **{n: (n,) for n in NUEVAS}, "los_tres": NUEVAS}
ESCALAS = {"w1": (1,), "multi": VENTANAS}


def vistas_nuevas(analisis: pd.DataFrame) -> dict[str, sparse.csr_matrix]:
    """Conteos por oración de las señales de orden de palabras."""
    comun = dict(alternate_sign=False, norm=None, lowercase=False)
    palabras = HashingVectorizer(
        analyzer="word", token_pattern=r"\S+", ngram_range=(1, 3), n_features=2**18, **comun
    )
    trios = HashingVectorizer(analyzer="char", ngram_range=(3, 3), n_features=2**15, **comun)
    return {
        "funcsec": palabras.transform(analisis.funcsec),
        "mascara": palabras.transform(analisis.mascara),
        "pos3": trios.transform(analisis.upos),
    }


def distancia_disponible(a: sparse.csr_matrix, b: sparse.csr_matrix) -> np.ndarray:
    """Distancia coseno por fila; NaN si algún lado no tiene ningún rasgo."""
    vacia = (np.asarray(a.sum(axis=1)).ravel() == 0) | (np.asarray(b.sum(axis=1)).ravel() == 0)
    similitud = np.asarray(normalize(a).multiply(normalize(b)).sum(axis=1)).ravel()
    return np.where(vacia, np.nan, 1.0 - similitud).astype(np.float32)


def distancias_v2(
    docs: list[Documento], analisis: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (distancias originales de v1, distancias corregidas con las señales nuevas)."""
    largos = [len(d.oraciones) for d in docs]
    pos = analisis.upos.tolist()
    pos_docs = [pos[i - n : i] for i, n in zip(np.cumsum(largos), largos)]
    originales = distancias_de_frontera(docs, pos_docs)

    textos = [o for d in docs for o in d.oraciones]
    vistas = {**vistas_por_oracion(textos, pos), **vistas_nuevas(analisis)}
    columnas = {}
    for w in VENTANAS:
        izq, der = matrices_de_ventana(np.array(largos), w)
        for nombre, x in vistas.items():
            columnas[f"{nombre}_w{w}"] = distancia_disponible(izq @ x, der @ x)
        for nombre in ("long", "lev"):  # siempre disponibles
            columnas[f"{nombre}_w{w}"] = originales[f"{nombre}_w{w}"].to_numpy()
    return originales, pd.DataFrame(columnas)


def fusionar(tabla: pd.DataFrame, columnas: list[str]) -> np.ndarray:
    """Promedio de las distancias disponibles en cada frontera (0 si no hay ninguna)."""
    x = tabla[columnas].to_numpy()
    disponibles = (~np.isnan(x)).sum(axis=1)
    return np.divide(np.nansum(x, axis=1), disponibles, out=np.zeros(len(x)), where=disponibles > 0)


def columnas_de(base: str, extra: str, escala: str) -> list[str]:
    vistas = (*CONJUNTOS_VISTAS[base], *EXTRAS[extra])
    return [f"{v}_w{w}" for v in vistas for w in ESCALAS[escala]]


def variantes_v2(corregidas: pd.DataFrame):
    """Genera (nombre, puntuación) para las 20 variantes de la rejilla."""
    for base, extra, escala in itertools.product(BASES, EXTRAS, ESCALAS):
        yield f"{base}|{extra}|{escala}", fusionar(corregidas, columnas_de(base, extra, escala))
