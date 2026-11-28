"""Reglas de decisión: de una puntuación continua a una predicción 0/1.

- "global": cambio si puntuación > umbral (un umbral por nivel).
- "documento": regla de la tesis, cambio si puntuación > μ + kσ dentro de cada documento.
  Equivale a umbralizar el puntaje z del documento con k.

El umbral y k se eligen SOLO con documentos de entrenamiento reservados para ajuste.
"""

import numpy as np

REGLAS = ("global", "documento")
REJILLA_K = np.arange(-1.0, 3.01, 0.25)


def z_por_documento(puntuacion: np.ndarray, id_doc: np.ndarray) -> np.ndarray:
    """(x - μ) / σ calculado dentro de cada documento (σ = 0 produce z = 0)."""
    n = np.bincount(id_doc)
    media = np.bincount(id_doc, puntuacion) / np.maximum(n, 1)
    centrada = puntuacion - media[id_doc]
    desviacion = np.sqrt(np.bincount(id_doc, centrada**2) / np.maximum(n, 1))
    d = desviacion[id_doc]
    return np.divide(centrada, d, out=np.zeros_like(centrada), where=d > 1e-9)


def curva_f1_macro(x: np.ndarray, y: np.ndarray, umbrales: np.ndarray) -> np.ndarray:
    """F1 macro (agrupando todos los pares) para cada umbral, en O(n log n)."""
    orden = np.argsort(x, kind="stable")
    x_ord = x[orden]
    positivos_hasta = np.concatenate([[0], np.cumsum(y[orden])])
    corte = np.searchsorted(x_ord, umbrales, side="right")  # predichos 0: x <= umbral

    n, p = len(y), positivos_hasta[-1]
    fn = positivos_hasta[corte]
    tn = corte - fn
    tp = p - fn
    fp = (n - corte) - tp
    f1_pos = np.divide(2 * tp, 2 * tp + fp + fn, out=np.zeros(len(corte)), where=tp > 0)
    f1_neg = np.divide(2 * tn, 2 * tn + fp + fn, out=np.zeros(len(corte)), where=tn > 0)
    return (f1_pos + f1_neg) / 2


def rejilla_umbrales(x: np.ndarray, regla: str) -> np.ndarray:
    if regla == "documento":
        return REJILLA_K
    cuantiles = np.unique(np.quantile(x, np.linspace(0, 1, 501)))
    return np.concatenate([[-np.inf], cuantiles, [np.inf]])


def ajustar_umbral(
    x: np.ndarray, y: np.ndarray, regla: str
) -> tuple[float, np.ndarray, np.ndarray]:
    """Devuelve (mejor umbral, rejilla, curva F1) sobre los datos de ajuste."""
    rejilla = rejilla_umbrales(x, regla)
    curva = curva_f1_macro(x, y, rejilla)
    return float(rejilla[np.argmax(curva)]), rejilla, curva
