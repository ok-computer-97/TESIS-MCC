"""Métrica oficial PAN 2026: F1 macro sobre todos los pares de un nivel.

La interpretación (pares agrupados, promedio de las clases 0 y 1) se comprobó
reproduciendo las líneas base "Predict 0" y "Predict 1" del artículo oficial.
"""

import numpy as np


def conteos_por_documento(y: np.ndarray, pred: np.ndarray, id_doc: np.ndarray) -> np.ndarray:
    """Matriz (documentos x 4) con TN, FP, FN, TP."""
    codigo = id_doc * 4 + y * 2 + pred
    return np.bincount(codigo, minlength=4 * (id_doc[-1] + 1)).reshape(-1, 4)


def metricas(conteos: np.ndarray) -> dict[str, np.ndarray]:
    """Métricas a partir de conteos [..., (TN, FP, FN, TP)]."""
    tn, fp, fn, tp = np.moveaxis(np.asarray(conteos, dtype=float), -1, 0)

    def div(a, b):
        return np.divide(a, b, out=np.zeros_like(a), where=b > 0)

    f1_cambio = div(2 * tp, 2 * tp + fp + fn)
    f1_sin_cambio = div(2 * tn, 2 * tn + fp + fn)
    return {
        "f1_macro": (f1_cambio + f1_sin_cambio) / 2,
        "f1_cambio": f1_cambio,
        "precision_cambio": div(tp, tp + fp),
        "recall_cambio": div(tp, tp + fn),
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "tp": tp,
    }


def bootstrap_f1(conteos: np.ndarray, replicas: int, semilla: int) -> np.ndarray:
    """F1 macro en cada réplica, remuestreando DOCUMENTOS (los pares no son independientes).

    Usar la misma semilla en dos métodos produce un bootstrap pareado.
    """
    rng = np.random.default_rng(semilla)
    n = len(conteos)
    pesos = rng.multinomial(n, np.full(n, 1 / n), size=replicas)
    return metricas(pesos @ conteos)["f1_macro"]
